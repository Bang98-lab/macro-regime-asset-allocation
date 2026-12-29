import unittest

import numpy as np
import pandas as pd

import pension_protocol as p
import pension_evaluation as ev
import pension_rebalance as rb
import pension_paths as paths
import pension_power as power


def fixture(start="2008-03-31", end="2017-12-29"):
    # Purely artificial business days, no asset, holiday or FX data downloads.
    dates = pd.bdate_range(start, end)
    s = pd.DataFrame({"date": dates})
    t = np.arange(len(dates))
    for i, name in enumerate(rb.ASSETS):
        s[name] = 100 + (39 if not i else 4) * np.cos(t / (30 + i))
    s["krw_per_usd"] = 1100. + t % 30
    s.loc[s.date == "2010-12-31", "krw_per_usd"] = np.nan
    s["has_fx"] = s.krw_per_usd.notna()
    s["monthly_review"] = ~dates.to_period("M").duplicated(keep="last")
    s.loc[[0, len(s)-1], "monthly_review"] = False
    s["quarterly_review"] = s.monthly_review & dates.month.isin([3, 6, 9, 12])
    s["possible_fill"] = s.monthly_review.shift(1, fill_value=False)
    return s


class TestProtocol(unittest.TestCase):
    def test_config_and_horizon(self):
        ev.check_protocol()
        oos = fixture("2017-12-29", "2025-12-31")
        weeks = ev.scheduled_pairs(oos, "W-FRI")
        self.assertEqual((len(weeks), len(ev.scheduled_pairs(oos, "M"))), (417, 96))
        months = ev.scheduled_pairs(oos, "M")
        ev.confirm_calendar(weeks, months)
        for bad in (weeks.iloc[1:], weeks.drop(index=10), weeks.iloc[::-1]):
            with self.assertRaises(ValueError):
                ev.confirm_calendar(bad, months)
        with self.assertRaises(ValueError):
            ev.confirm_calendar(weeks, months.iloc[:-1])
        self.assertEqual(weeks.end_date.iloc[-1], pd.Timestamp("2025-12-26"))
        with self.assertRaises(ValueError):
            ev.freeze_cutoff(weeks)

    def test_no_fx_filter_in_training_or_future_rows(self):
        weeks = ev.scheduled_pairs(fixture(), "W-FRI")
        self.assertEqual((len(weeks), weeks.valid_fx.sum()), (508, 506))
        cutoff = ev.freeze_cutoff(weeks)
        self.assertAlmostEqual(cutoff, np.quantile(weeks.ACWI, .10))
        grid = ev.paired_grid(weeks, cutoff)
        self.assertEqual(grid.IEF_effect_bp.isna().sum(), 2)
        with self.assertRaises(ValueError):
            ev.freeze_cutoff(weeks[weeks.valid_fx])
        with self.assertRaises(ValueError):
            ev.freeze_cutoff(pd.concat([weeks, weeks.iloc[-1:]]))

    def test_events_and_ties(self):
        self.assertEqual(p.stress_mask([-.05, -.04, 0, .1], -.05).tolist(), [True, False, False, False])
        self.assertEqual(p.stress_mask([-.05, 0., .1], .2).tolist(), [True, False, False])
        s = np.array([1, 1, 0, 1, 0, 0, 1], dtype=bool)
        self.assertEqual(p.events(s).tolist(), [1, 1, 0, 1, 0, 0, 2])

    def test_krw_attribution_and_zero_loss(self):
        a = np.zeros((4, 5))
        a[:, 2] = .02
        a[:, 0] = [-.1, .05, -.002, 0]
        g = p.paired_effects(a, [.01, 0, 0, np.nan])
        self.assertAlmostEqual(g["cross"][0], .0002)
        np.testing.assert_allclose(g["IEF_effect_bp"][:3], [30.3, 0, 12], atol=1e-9)
        self.assertTrue(np.isnan(g["base_krw"][-1]))
        self.assertEqual(g["GLD_effect_bp"][0], 0)

    def test_episode_removal_does_not_join_events(self):
        s = np.array([1, 1, 0, 0, 1, 0, 1], dtype=bool)
        out = p.episode_sensitivity([1., np.nan, 55., -1., 2., 16., 4.], s)
        self.assertEqual([o["mean_without_bp"] for o in out], [3., 1.])
        self.assertEqual([o["weeks"] for o in out], [1, 2])
        self.assertIsNone(p.episode_sensitivity([1], np.array([True]))[0]["mean_without_bp"])

    def test_fx_flags_and_omitted_weeks(self):
        frame = fixture()
        days = frame.date.between("2009-01-05", "2009-01-09")
        with self.assertRaises(ValueError):
            ev.scheduled_pairs(frame[~days], "W-FRI")
        weekly = ev.scheduled_pairs(frame, "W-FRI")
        weekly.loc[0, "valid_fx"] = False
        with self.assertRaises(ValueError):
            ev.paired_grid(weekly, -.02)

    def test_sparse_zero_and_wrong_input(self):
        s = np.arange(120) % 4 == 0
        self.assertEqual(p.primary_test(np.zeros(120), s)["reason"], "zero_variation")
        self.assertIsNone(p.primary_test(np.ones(120), ~s & False)["p"])
        self.assertEqual(p.primary_test(np.arange(120), np.ones(120, bool))["episodes"], 1)
        self.assertEqual(p.primary_test(np.full(120, np.nan), s)["usable"], 0)
        with self.assertRaises(ValueError):
            p.primary_test([1, 2], np.ones(3, bool))

    def test_hac_keeps_gaps(self):
        # Only lag 2 contributes. Bartlett weight 3/5, cross product -1.
        mean, se = p._mean_se(np.array([1., np.nan, 3., np.nan, np.nan]))
        self.assertEqual(mean, 2)
        self.assertAlmostEqual(se, np.sqrt(2 - 2 * .6) / 2)

    def test_matched_bootstrap(self):
        rng = np.random.default_rng(77)
        s = np.arange(200) % 4 == 0
        d = rng.normal(20, 2, 200)
        indices = p.block_indices(rng, 200, 8, 20)
        self.assertTrue((np.diff(indices.reshape(-1, 8), axis=1) == 1).all())
        a = p.primary_test(d, s, draws=399)
        d[~s] = -1e5
        self.assertEqual(a, p.primary_test(d, s, draws=399))
        b = p.primary_test(-d, s, draws=399)
        self.assertEqual(a["p"], b["p"])
        self.assertTrue(a["material"] and not b["material"])
        self.assertLessEqual(a["p"], .05)

    def test_fractional_es_and_unrecovered(self):
        self.assertAlmostEqual(p.expected_shortfall(np.arange(15) - 2), 2.5/1.5)
        s = fixture()
        hist = rb.ledger(s, "hold", 0)
        hist["krw"] = np.where(s.has_fx, np.linspace(2, 1, len(s)), np.nan)
        m = ev.ledger_metrics(hist)
        self.assertEqual(m["valid_months"], 115)
        self.assertAlmostEqual(m["max_drawdown"], .5)
        self.assertIsNone(m["recovery_days"])
        self.assertEqual(m["turnover_per_year"], 0)

    def test_monthly_replay_matches_daily_ledger(self):
        s = fixture("2010-03-31", "2012-03-30")
        m = paths.month_moves(s)
        direct = paths.stitch(m, [(0, 12), (12, 12)])
        for policy in rb.POLICIES:
            for bp in [0, 25]:
                daily = ev.ledger_metrics(rb.ledger(s, policy, bp))
                monthly, growth = paths.replay(direct, policy, bp)
                np.testing.assert_allclose(monthly, daily["monthly"], atol=1e-11)
                self.assertAlmostEqual(growth, daily["cagr"])
        self.assertEqual(paths.policy_intervals(s)["reason"], "sparse_months")

    def test_block_boundaries_do_not_fill_internal_fx(self):
        m = paths.month_moves(fixture())
        rng = np.random.default_rng(1)
        blocks = paths.sample_blocks(m[2], rng)
        self.assertEqual(sum(n for _, n in blocks), 117)
        self.assertTrue(all(i % 3 == 0 and np.isfinite(m[2][[i, i+n]]).all()
                            for i, n in blocks))
        with self.assertRaises(ValueError):
            paths.stitch(m, [(0, 33), (33, 84)])
        self.assertEqual(paths.policy_intervals(fixture(), draws=100)["status"], "secondary")

    def test_synthetic_scenarios_are_repeatable(self):
        sim = p.SPEC["simulation"]
        a, b = [power.scenario(np.random.default_rng(10), 417, .1, .4, sim) for _ in range(2)]
        for x, y in zip(a, b):
            np.testing.assert_array_equal(x, y)

    def test_partial_requires_both_evidence_and_budget(self):
        metrics = {"band": dict(valid_months=96, turnover_per_year=.20, es90=.05),
                   "partial": dict(valid_months=96, turnover_per_year=.14, es90=.05,
                                   max_gap_pp=9.)}
        ci = {"status": "secondary", "es_delta": {"interval": [-.01, .03]},
              "growth_delta": {"interval": [-.0009, .001]}}
        screen = paths.policy_screen(metrics, ci)
        self.assertTrue(screen["partial_candidate"])
        self.assertFalse(screen["band_es_lower"])
        metrics["partial"]["max_gap_pp"] = 11.
        self.assertFalse(paths.policy_screen(metrics, ci)["partial_candidate"])
        metrics["partial"]["max_gap_pp"] = 10.
        ci["growth_delta"]["interval"][0] = -.001
        self.assertFalse(paths.policy_screen(metrics, ci)["partial_candidate"])
        ci["growth_delta"]["interval"] = None
        self.assertIsNone(paths.policy_screen(metrics, ci)["partial_candidate"])
