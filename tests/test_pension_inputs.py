from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

import pension_data as data


class ExactInputsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily, cls.marks = data.fx_panel()
        # Invented fixtures for CI only, never published as market observations.
        cls.prices = data.synthetic(cls.daily.index) + 1

    def test_exact_levels_and_gaps(self):
        tables = data.exact_inputs(self.prices, self.daily, self.marks)
        self.assertEqual([len(x) for x in tables.values()], [2435, 496, 115])
        self.assertFalse(any(x.isna().any().any() for x in tables.values()))
        days = tables["daily.csv"]
        self.assertTrue(days.session_number.diff().gt(1).any())
        for freq in ("weekly", "monthly"):
            pairs = tables[f"{freq}_pairs.csv"]
            dates = self.marks.loc[self.marks.frequency == freq, "scheduled_date"].tolist()
            allowed = set(zip(dates, dates[1:]))
            self.assertTrue(set(zip(pairs.start_date, pairs.end_date)) <= allowed)
            for side in ("start", "end"):
                day = pairs[side + "_date"]
                values = self.prices.loc[day, "IEF"].to_list()
                self.assertEqual(values, pairs[side + "_IEF"].to_list())
                self.assertEqual(self.daily.loc[day, "krw_per_usd"].to_list(),
                                 pairs[side + "_krw_per_usd"].to_list())
                self.assertNotIn(pd.Timestamp("2010-12-31"), set(day))

    def test_refuse_demo_or_corrupted_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(data, "LOCAL", Path(tmp)):
            demo = data.local_panel("demo", self.daily, None)
            with self.assertRaisesRegex(ValueError, "real ETF"):
                data.export_inputs(demo, self.daily, self.marks)
            with patch.object(data, "download", return_value=self.prices):
                folder = data.local_panel("download", self.daily, None)
            data.export_inputs(folder, self.daily, self.marks)
            (folder / "prices.csv").write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError, "manifest"):
                data.export_inputs(folder, self.daily, self.marks)

    def test_reject_ad_hoc_pair(self):
        marks = self.marks.copy()
        marks.loc[0, "exact_pair"] = True
        with self.assertRaisesRegex(ValueError, "endpoints"):
            data.exact_inputs(self.prices, self.daily, marks)
