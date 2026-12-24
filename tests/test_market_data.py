import unittest

import pandas as pd

from market_data import ASSETS, MONTHS, calculate


class TestReturns(unittest.TestCase):
    def setUp(self):
        self.dates = MONTHS.to_timestamp("M")
        self.p = pd.DataFrame(100., index=self.dates, columns=ASSETS)
        self.fx = pd.Series(1000., index=self.dates)

    def test_compounding(self):
        self.p.iloc[1, 0] = 102
        self.fx.iloc[1] = 970
        out = calculate(self.p, self.fx)
        self.assertEqual(out["krw"].shape, (96, 5))
        self.assertAlmostEqual(out["krw"].iloc[0, 0], -0.0106)

    def test_previous_fx_only(self):
        self.fx.iloc[1] = None
        self.fx.loc[self.dates[1] - pd.Timedelta(days=1)] = 990
        self.fx.loc[self.dates[1] + pd.Timedelta(days=1)] = 800
        out = calculate(self.p, self.fx.sort_index())
        self.assertAlmostEqual(out["krw"].iloc[0, 0], -0.01)

    def test_reject_bad_data(self):
        for p, fx in [(self.p.drop(self.dates[1]), self.fx),
                      (self.p, self.fx.iloc[1:]),
                      (pd.concat([self.p, self.p.tail(1)]), self.fx),
                      (self.p * 0, self.fx),
                      (self.p.shift(), self.fx),
                      (self.p, self.fx.shift(freq="31D"))]:
            with self.subTest(rows=len(p)), self.assertRaises(ValueError):
                calculate(p, fx)

    def test_asset_fx_correlation(self):
        self.fx.iloc[1] = 1100
        self.p.iloc[1, 0] = 110
        report = calculate(self.p, self.fx)["summary"]
        self.assertAlmostEqual(report.loc["ACWI", "usd_fx_correlation"], 1.)
        self.assertTrue(pd.isna(report.loc["AGG", "usd_fx_correlation"]))
