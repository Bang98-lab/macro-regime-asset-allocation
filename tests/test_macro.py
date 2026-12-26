import unittest

import pandas as pd

from macro import DATES, classify, parse, signal


class TestMacro(unittest.TestCase):
    def setUp(self):
        self.d = DATES[0]
        self.s = pd.Series(100., index=pd.period_range("2008-08", "2009-11", freq="M"))

    def test_signs(self):
        self.assertEqual(classify(1, 1), "overheating")
        self.assertEqual(classify(1, 0), "goldilocks")
        self.assertEqual(classify(0, 1), "stagflation")
        self.assertEqual(classify(-1, -1), "slowdown")
        with self.assertRaises(ValueError):
            classify(float("nan"), 1)

    def test_common_month_and_calendar_lags(self):
        cpi = self.s.copy()
        cpi.iloc[-1] = 102
        ip = self.s.copy()
        ip.iloc[-4] = 105
        ip.loc[pd.Period("2009-12")] = 300
        row = signal(self.d, ip, cpi)
        self.assertEqual(str(row["target_month"]), "2010-01")
        self.assertEqual(str(row["observed_month"]), "2009-11")
        self.assertAlmostEqual(row["INDPRO_change_pp"], -5)
        self.assertAlmostEqual(row["CPIAUCSL_change_pp"], 2)

    def test_missing_lag(self):
        with self.assertRaises(ValueError):
            signal(self.d, self.s.drop(self.s.index[-4]), self.s)

    def test_bad_vintage(self):
        for csv in [b"date,INDPRO_20100131\n2009-11-01,99",
                    b"date,INDPRO_20091231\n2010-01-01,99",
                    b"date,INDPRO_20091231\n2009-11-01,99\n2009-11-01,99"]:
            with self.assertRaises(ValueError):
                parse(csv, "INDPRO", self.d)
