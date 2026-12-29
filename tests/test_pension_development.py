"""No private data, network or holdout. Simulated prices run on the public development calendar."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

import pension_crosscheck as cross
import pension_data as data
import pension_development as d


class DevelopmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily, cls.marks = data.fx_panel()
        rng = np.random.default_rng(37)
        returns = rng.normal(0., [.021, .003, .005, .009, .0002], (len(cls.daily), 5))
        cls.prices = pd.DataFrame(100 * np.cumprod(1 + returns, axis=0),
                                  columns=d.ASSETS, index=cls.daily.index).rename_axis("Date")
        cls.s = data.rebalance_tables(cls.prices, cls.daily, cls.marks)["sessions.csv"]
        cls.w = d.ev.scheduled_pairs(cls.s, "W-FRI")
        cls.m = d.ev.scheduled_pairs(cls.s, "M")

    def test_source_lock_and_alternate_output(self):
        with TemporaryDirectory() as tmp, patch.object(data, "LOCAL", Path(tmp)), \
                patch.object(data, "download", return_value=self.prices):
            folder = data.local_panel("download", self.daily, None)
            with self.assertRaisesRegex(ValueError, "Snapshot differs"):
                d.inputs(folder)
            s, w, m, src = d.inputs(folder, alternate=True)
            self.assertEqual(src["sample"], "alternate_development")
            self.assertEqual((len(s), len(w), len(m)), (2458, 508, 117))
            with self.assertRaises(ValueError):
                d.run(folder, alternate=True, check=True)
            (folder / "prices.csv").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "manifest mismatch"):
                d.inputs(folder, alternate=True)

    def test_scheduled_boundaries_not_row_counts(self):
        d.verify_grid(self.s, self.w, self.m, self.marks)
        for key in ("start_date", "end_date", "valid_fx"):
            frame = self.w.copy()
            frame.loc[15, key] = (not frame.loc[15, key] if key == "valid_fx"
                                  else frame.loc[15, key] - pd.Timedelta(days=1))
            with self.assertRaisesRegex(ValueError, "calendar or FX mask"):
                d.verify_grid(self.s, frame, self.m, self.marks)

    def test_cutoffs_and_common_day(self):
        cal, common = d.calibrate(self.s, self.w, self.m, {})
        self.assertEqual((len(common), common.valid_fx.sum()), (508, 508))
        self.assertEqual(cal["windows"]["usd_week"]["first_start"], "2008-04-04")
        self.assertEqual(cal["windows"]["usd_month"]["first_start"], "2008-03-31")
        self.assertAlmostEqual(cal["cutoffs"]["usd_month_10"], np.quantile(self.m.ACWI, .1))
        local = d.krw(self.w.ACWI, self.w.krw_per_usd).dropna()
        self.assertEqual(len(local), 496)
        self.assertAlmostEqual(cal["cutoffs"]["krw_week_10"], np.quantile(local, .1))
        dates = self.marks.loc[self.marks.frequency == "weekly", "last_common_date"]
        np.testing.assert_array_equal(dates.iloc[1:], common.end_date)

    def test_uncompressed_inference_and_attribution(self):
        cal, common = d.calibrate(self.s, self.w, self.m, {})
        original = d.p.primary_test
        with patch.object(d.p, "primary_test", side_effect=lambda *a, **k: original(*a, draws=199, **k)):
            result, df, leave = d.allocation(self.s, self.w, self.m, common, cal["cutoffs"])
        self.assertEqual(len(df), 508)
        self.assertEqual(df.IEF_effect_bp.isna().sum(), 12)
        self.assertEqual(len(leave), result["rq2"]["episodes"])
        self.assertEqual(result["rq2"]["stress_total"], 51)
        self.assertEqual(len(result["sensitivity"]["definitions"]), 6)
        self.assertEqual(result["coverage"]["normal"] + result["rq2"]["usable"], 496)
        r = result["rq1"]
        self.assertAlmostEqual(r["total_pp"], r["bond_pp"] + r["fx_pp"] + r["interaction_pp"])
        json.loads(d.json_bytes(result))

    def test_catch_accounting_or_timing_error(self):
        book = d.rb.ledger(self.s, "quarter", 5)
        metrics = d.ev.ledger_metrics(book)
        moves = d.paths.month_moves(self.s)
        d.audit_ledger(self.s, book, metrics, moves, "quarter", 5)
        for col in ("order_processed", "gross_usd", "fee_usd", "krw"):
            bad = book.copy()
            bad.loc[15, col] = not bad.loc[15, col] if col == "order_processed" else -1.
            with self.assertRaises(ValueError):
                d.audit_ledger(self.s, bad, metrics, moves, "quarter", 5)

    def test_independent_implementation(self):
        # CSV reader sees empty fields at missing marks just as it would in sessions.csv.
        import csv
        rows = list(csv.DictReader(data.as_csv(self.s).decode().splitlines()))
        cut, n, value = cross.check_loss(rows)
        grid = d.ev.paired_grid(self.w, d.ev.freeze_cutoff(self.w))
        self.assertAlmostEqual(cut, d.ev.freeze_cutoff(self.w))
        self.assertEqual(n, (grid.stress & grid.valid_fx).sum())
        self.assertAlmostEqual(value, grid.loc[grid.stress, "IEF_effect_bp"].mean())
        for name in d.rb.POLICIES:
            monthly = d.paths.replay(d.paths.month_moves(self.s), name, 25)
            self.assertAlmostEqual(cross.net_cagr(rows, name, 25), monthly[1], places=10)

    def test_changed_local_result_is_detected(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for name in ("06_calibration.json", "06_results.json"):
                (dest / name).write_bytes(d.json_bytes({"synthetic": True}))
            sample = pd.DataFrame([{"cost_bp": 5, "policy": "quarter", "cagr": 0.015}])
            sample.to_csv(dest / "06_policies.csv", index=False)
            record = {"synthetic": True}
            d.check_local(dest, record, record, sample)
            sample.loc[0, "cagr"] += 1e-5
            with self.assertRaisesRegex(ValueError, "cagr"):
                d.check_local(dest, record, record, sample)

    def test_crosscheck_rejects_unverified_file(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "example.csv"
            path.write_bytes(data.as_csv(self.s))
            with self.assertRaisesRegex(ValueError, "original development"):
                cross.verify(path)


if __name__ == "__main__":
    unittest.main()
