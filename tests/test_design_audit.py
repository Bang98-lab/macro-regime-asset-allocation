import unittest

import pandas as pd
import exchange_calendars as xc

from design_audit import ASSETS, EARLY, LONG, check_inputs, check_prices


class TestDesignAudit(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(len(EARLY), 21)
        self.assertEqual(str(EARLY[-1].to_period("M")+1), "2009-12")
        self.assertEqual(len(LONG), 223)
        self.assertLess(LONG[-1], pd.Period("2018-01"))

    def test_calendar_lags_and_cutoff(self):
        v = pd.Period("2008-03")
        a = pd.Series(1., index=pd.period_range(v-17, v, freq="M"))
        self.assertEqual(check_inputs(a, a.iloc[:-1], v), v-1)
        for series in (a, a.drop([v, v-16]), a.iloc[:-4]):
            with self.assertRaises(ValueError):
                check_inputs(series, series, v)

    def test_no_future_fx_or_missing_session(self):
        dates = xc.get_calendar("XNYS", start="2008-03-31", end="2009-12-31").sessions
        p = pd.DataFrame(1., index=dates, columns=ASSETS)
        fx = pd.Series(1000., index=dates)
        self.assertEqual(check_prices(p, fx)[1:], (22, 0))
        with self.assertRaises(ValueError):
            check_prices(p, fx.iloc[1:])
        with self.assertRaises(ValueError):
            check_prices(p.drop(dates[3]), fx)
