"""Public exhibits and synthetic daily weights only."""
import unittest
from xml.etree import ElementTree

import pandas as pd

import pension_committee as ic


class CommitteeTest(unittest.TestCase):
    def test_uses_unrounded_differences_and_correct_sign(self):
        rec = {("quarter", c): {"cagr": "0.10000"} for c in ic.COSTS}
        rec.update({("band", c): {"cagr": "0.099994"} for c in ic.COSTS})
        rec["band", 5] = {"cagr": "0.100015"}
        series = ic.cost_effect(rec)
        self.assertEqual(series[0]["band_minus_quarter_bp"], -.06)
        self.assertEqual(series[1]["change_from_zero_cost_bp"], .21)

    def test_boundaries_and_weekends(self):
        dates = pd.bdate_range("2021-04-01", periods=7)
        weights = pd.Series([.55, .66, .67, .65, .54, .53, .55], index=dates)
        self.assertEqual(ic.runs(weights), {"days": 4, "runs": 2, "longest": 2,
                                           "first": "2021-04-02", "last": "2021-04-05"})
        self.assertEqual(ic.runs(weights.clip(.55, .65))["days"], 0)

    def test_invalid_weight_or_dates(self):
        idx = pd.date_range("2020-03-01", periods=2)
        for data in (pd.Series([.5, float("nan")], index=idx),
                     pd.Series([.5, .6], index=idx[::-1]),
                     pd.Series([.5, .6], index=[idx[0], idx[0]])):
            with self.assertRaises(ValueError):
                ic.runs(data)

    def test_no_implicit_write(self):
        with self.assertRaises(ValueError):
            ic.audit(write=True)

    def test_public_memo(self):
        result = ic.audit()
        ElementTree.parse(ic.FIGURE)
        memo = (ic.DOC / "08_Committee.md").read_text(encoding="utf-8")
        hold = result["07"]
        for entry in hold["annual_cagr_spread"]:
            self.assertIn(f'{entry["band_minus_quarter_bp"]:+.2f}bp', memo)
        self.assertIn(f'{hold["annual_cagr_spread"][1]["change_from_zero_cost_bp"]:.2f}bp', memo)
        periods = hold["outside_55_65_at_close"]
        self.assertEqual(periods["band"]["restored_on"], "2021-05-03")
        self.assertEqual(periods["band"]["longest"], 21)
        self.assertEqual(periods["quarter"]["longest"], 15)
        self.assertIn(f'{periods["band"]["days"] - periods["quarter"]["days"]}일', memo)
        self.assertIn("08_trading.svg", memo)
        self.assertNotIn("data/local/", memo)


if __name__ == "__main__":
    unittest.main()
