import unittest

import numpy as np
import pandas as pd

from krw_study import (ASSETS, POLICY, describe, hedge, intervals, risk, scenarios,
                       screen, stress_mask, translate)


class TestKrwStudy(unittest.TestCase):
    def setUp(self):
        self.usd = pd.DataFrame(np.random.default_rng(12).normal(0, .03, (117, 5)),
                                columns=ASSETS)
        self.f = pd.Series(np.linspace(-.05, .05, 117))
        self.krw = translate(self.usd, self.f)

    def test_contributions_and_common_fx(self):
        parts, stats = describe(self.usd, self.f)
        self.assertEqual(len(parts), 12)
        np.testing.assert_allclose(parts.bond+parts.fx+parts.interaction, parts.total)
        np.testing.assert_allclose(parts.excess, (self.usd.IEF-self.usd.BIL).loc[parts.index]
                                   * (1 + parts.fx))
        self.assertAlmostEqual(stats.loc["IEF", "excess_over_BIL"], parts.excess.mean())

    def test_tie_and_krw_reselection(self):
        self.assertEqual(stress_mask(pd.Series([1, 1, 1])).tolist(), [True, False, False])
        flat = self.usd*0
        rows, _ = describe(flat, -self.f, currency="KRW")
        self.assertEqual(rows.index.tolist(), list(range(105, 117)))

    def test_full_hedge_leaves_interaction(self):
        r = hedge(self.krw.IEF, self.f, 1., -.012)
        np.testing.assert_allclose(r, self.usd.IEF*(1+self.f)-.001)
        with self.assertRaises(ValueError):
            hedge(self.krw.IEF, self.f, 1.1, 0.)
        with self.assertRaises(ValueError):
            translate(self.usd, self.f[::-1])

    def test_equivalent_notionals(self):
        for asset, h in [("IEF", 1.), ("ACWI", 1/3)]:
            separate = self.krw.copy()
            separate[asset] = hedge(self.krw[asset], self.f, h, .02)
            np.testing.assert_allclose(separate @ POLICY,
                                       hedge(self.krw @ POLICY, self.f, .15, .02))

    def test_es_weight_and_initial_drawdown(self):
        result = risk(pd.Series([-.20, -.10] + [0.]*13))
        self.assertAlmostEqual(result["es90"], .25/1.5)
        self.assertAlmostEqual(result["mdd"], -.28)

    def test_block_resampling_retains_pairing(self):
        self.usd["IEF"] = self.f
        self.usd["BIL"] = self.f
        np.testing.assert_allclose(intervals(self.usd, self.f, reps=100), 0.)

    def test_constraints_all_scenarios_and_ties(self):
        grid = scenarios(self.krw, self.f)
        grid["cagr"] = 0.
        grid["es90"] = .05
        self.assertEqual(screen(grid)[1], 0.)
        grid.loc[grid.h == .5, "es90"] = .03
        grid.loc[(grid.h == .5) & (grid.carry < 0), "cagr"] = -.009
        self.assertEqual(screen(grid)[1], 0.)
        self.assertEqual(screen(grid, .01)[1], .5)
        with self.assertRaises(ValueError):
            screen(grid.iloc[:-1])
