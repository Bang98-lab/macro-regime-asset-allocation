"""Holdout integrity tests using public FX, simulated prices and aggregate files only."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

import numpy as np
import pandas as pd

import pension_comparison as comparison
import pension_development as dv
import pension_holdout as h


class HoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = h.verify()
        gen = np.random.default_rng(132)
        usd = np.exp(gen.normal(0., [.017, .004, .006, .01, .0002],
                                size=(len(cls.fx), 5))).cumprod(axis=0)
        cls.prices = pd.DataFrame(100*usd, index=cls.fx.index, columns=h.ASSETS).rename_axis("Date")
        cls.s = h.sessions(cls.prices, cls.fx)

    def test_calibration_identity_including_crlf(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "cal.json"
            raw = h.CALIBRATION.read_text(encoding="utf-8")
            path.write_bytes(raw.replace("\n", "\r\n").encode())
            self.assertEqual(h.fixed_cutoffs(path), h.fixed_cutoffs())
            cal = json.loads(raw)
            cal["cutoffs"]["usd_week_10"] += 1e-6
            path.write_bytes(h.json_bytes(cal))
            with self.assertRaisesRegex(ValueError, "cutoffs changed"):
                h.fixed_cutoffs(path)

    def test_horizon_keeps_partial_week_out_of_weekly_test_only(self):
        w, m, common = h.grids(self.s)
        self.assertEqual((len(w), w.valid_fx.sum(), len(common)), (417, 407, 417))
        self.assertEqual((len(m), m.valid_fx.sum()), (96, 94))
        self.assertEqual(str(w.end_date.iloc[-1].date()), "2025-12-26")
        self.assertEqual(str(m.end_date.iloc[-1].date()), "2025-12-31")
        self.assertEqual(str(w.start_date.iloc[0].date()), "2017-12-29")
        self.assertTrue(self.s.monthly_review[self.s.date == "2021-12-31"].item())
        self.assertTrue(self.s.possible_fill[self.s.date == "2022-01-03"].item())
        self.assertEqual(m.loc[~m.valid_fx, "end_date"].dt.strftime("%Y-%m").tolist(),
                         ["2021-12", "2022-01"])

    def test_bad_price_grid(self):
        damaged = self.prices.copy()
        damaged.iloc[7, 3] = np.nan
        for prices in (damaged, self.prices.iloc[1:], self.prices.iloc[::-1],
                       self.prices.iloc[:, ::-1], self.prices.iloc[:-1]):
            with self.assertRaises(ValueError):
                h.read_prices(h.data.as_csv(prices.reset_index()), self.fx.index)

    def test_run_rejects_unmatched_snapshot(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "prices.csv"
            path.write_bytes(h.data.as_csv(self.prices.reset_index()))
            with self.assertRaisesRegex(ValueError, "ETF snapshot differs"):
                h.run(path)
            with self.assertRaisesRegex(ValueError, "ETF snapshot differs"):
                h.run(path, alternate=True, check=True)

    def test_no_holdout_quantiles_and_independent_loss(self):
        w, m, common = h.grids(self.s)
        cuts = h.fixed_cutoffs()
        test = h.protocol.primary_test
        with patch.object(h.protocol, "primary_test",
                          side_effect=lambda *a, **k: test(*a, draws=199, **k)), \
                patch.object(h.protocol, "threshold", side_effect=AssertionError("Refit")), \
                patch.object(h.independent, "quantiles", side_effect=AssertionError("Refit")):
            results, effects, _ = dv.allocation(self.s, w, m, common, cuts)
            h.crosscheck(self.s, cuts["usd_week_10"], results, pd.DataFrame())
        expected = w.ACWI.le(cuts["usd_week_10"]) & w.valid_fx
        self.assertEqual(int(expected.sum()), results["rq2"]["usable"])
        self.assertEqual(len(effects), 417)
        self.assertEqual(results["sensitivity"]["definitions"]["usd_month_10"]["stress"],
                         int(m.ACWI.le(cuts["usd_month_10"]).sum()))

    def test_trading_costs_and_missing_fx(self):
        moves = h.dev.paths.month_moves(self.s)
        for name in h.dev.rb.POLICIES:
            ledger = h.dev.rb.ledger(self.s, name, 5)
            met = h.ev.ledger_metrics(ledger)
            h.dev.audit_ledger(self.s, ledger, met, moves, name, 5, expected_months=94)
            self.assertEqual(int(ledger.krw.isna().sum()), 23)
            self.assertEqual(int(ledger.usd.isna().sum()), 0)

    def test_signs_use_asset_and_account_separately(self):
        frame = pd.DataFrame(dict(stress=[True, True, False, True], valid_fx=[True, True, True, False],
                                  bond=[-.01, .01, .03, -.07], fx=[.02, -.02, .02, .09],
                                  IEF_effect_bp=[-3., 1., 1., np.nan]))
        frame["cross"] = frame.bond * frame.fx
        post = h.exploratory(frame)
        self.assertEqual(post["negative_usd_positive_krw"], 1)
        self.assertEqual(post["positive_ief_krw_but_larger_account_loss"], 1)
        self.assertEqual(post["smaller_loss_mean_bp"], 1)
        self.assertEqual(post["larger_loss_mean_bp"], -3)

    def test_offline_public_tables_and_graph(self):
        config, dev, test = comparison.read_both()
        plot = comparison.graph(config, dev, test)
        self.assertEqual(plot, (h.DOC / "07_comparison.svg").read_text(encoding="utf-8"))
        self.assertTrue(ElementTree.fromstring(plot).tag.endswith("svg"))
        table = pd.read_csv(h.DOC / "07_policies.csv")
        h.published_check(test, table)
        table.loc[0, "es90"] += 1e-4
        with self.assertRaisesRegex(ValueError, "es90"):
            h.published_check(test, table)


if __name__ == "__main__":
    unittest.main()
