import unittest

import numpy as np
import pandas as pd

import pension_data as data
import pension_rebalance as rb


class RebalanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily, cls.marks = data.fx_panel()
        cls.prices = data.synthetic(cls.daily.index) + 1
        cls.tables = data.rebalance_tables(cls.prices, cls.daily, cls.marks)

    def test_all_sessions_and_turn_of_year(self):
        s, cal = self.tables.values()
        self.assertEqual((len(s), len(cal), cal.quarterly_review.sum()), (2458, 116, 38))
        self.assertEqual(s.krw_per_usd.isna().sum(), 23)
        self.assertTrue(cal.fill_has_fx.all())
        [day] = cal[~cal.review_has_fx].itertuples()
        self.assertEqual(day.review_date, pd.Timestamp("2010-12-31"))
        self.assertEqual(day.next_close, pd.Timestamp("2011-01-03"))
        self.assertEqual(s.date[s.possible_fill].tolist(), cal.next_close.tolist())
        self.assertFalse(s.monthly_review.iloc[[0, -1]].any())

    def test_dropped_session_and_example_rejected(self):
        for bad in (self.prices.iloc[1:], data.synthetic(self.daily.index)):
            with self.assertRaises(ValueError):
                data.rebalance_tables(bad, self.daily, self.marks)

    def test_endpoint_and_strict_band(self):
        for stock in (.55, .65):
            w = np.array([stock, 1-stock, 0, 0, 0])
            self.assertIsNone(rb.decision("band", w, True))
        w = np.array([.64, .09, .14, .09, .04])
        self.assertIsNotNone(rb.decision("asymmetric", w, False))
        self.assertIsNone(rb.decision("quarter", w, False))
        self.assertIsNotNone(rb.decision("quarter", w, True))

    def example(self):
        s = self.tables["sessions.csv"].iloc[:4].copy()
        s[list(rb.ASSETS)] = 100.0
        s["ACWI"] = [100., 50., 50., 55.]
        s["monthly_review"] = [False, True, False, False]
        s["quarterly_review"] = False
        s["possible_fill"] = [False, False, True, False]
        s["krw_per_usd"] = [1000., np.nan, 1000., 1000.]
        s["has_fx"] = s.krw_per_usd.notna()
        return s

    def test_decide_on_missing_fx_day_then_fill_with_cost(self):
        s = self.example()
        full = rb.ledger(s, "band", 10, 100)
        self.assertEqual(full.signal.tolist(), [False, True, False, False])
        self.assertEqual(full.order_processed.tolist(), [False, False, True, False])
        self.assertTrue(np.isnan(full.krw[1]))
        self.assertAlmostEqual(full.usd[1], 70)
        self.assertAlmostEqual(full.w_ACWI[2], .60)
        self.assertGreater(full.fee_usd[2], 0)
        self.assertAlmostEqual(full.fee_usd[2], full.gross_usd[2] / 1000)
        self.assertAlmostEqual(full.usd[2] + full.fee_usd[2], 70)
        self.assertAlmostEqual(full.usd[3], full.usd[2] * 1.06)
        self.assertAlmostEqual(rb.ledger(s, "partial", 0).w_ACWI[2], (.60 + 3/7)/2)
        self.assertFalse(rb.ledger(s, "hold", 10).order_processed.any())

    def test_no_lookahead_or_fx_signal(self):
        s = self.example()
        new = s.copy()
        new.loc[2, "ACWI"] = 100.
        new.loc[0, "krw_per_usd"] = 1300.
        for policy in rb.POLICIES:
            a, b = [rb.ledger(x, policy, 5) for x in (s, new)]
            self.assertEqual(a.signal[1], b.signal[1])
            self.assertEqual(a.usd[1], b.usd[1])
            if a.signal[1]:
                self.assertAlmostEqual(a.w_ACWI[2], b.w_ACWI[2])

    def test_wrong_fill_schedule_rejected(self):
        s = self.example()
        s.loc[1, "possible_fill"] = True
        with self.assertRaises(ValueError):
            rb.ledger(s, "band", 0)
