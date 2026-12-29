from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

import pension_data as data


class PublicInputsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily, cls.marks = data.fx_panel()

    def test_public_snapshots_and_rebuilt_files(self):
        data.verify(data.public_files(self.daily, self.marks))
        self.assertEqual(len(self.daily), 2458)
        self.assertEqual(int(self.daily.has_fx.sum()), 2435)
        self.assertEqual(len(self.marks), 627)
        self.assertTrue(self.daily.index.is_unique)
        self.assertFalse(self.daily.has_fx.loc["2010-12-31"])
        self.assertTrue(pd.isna(self.daily.krw_per_usd.loc["2010-12-31"]))

    def test_endpoints_and_no_bridge_across_missing_week(self):
        weeks = self.marks[self.marks.frequency == "weekly"].set_index("scheduled_date")
        self.assertFalse(weeks.loc["2011-01-07", "exact_pair"])
        self.assertTrue(weeks.loc["2011-01-07", "common_pair"])
        self.assertEqual(weeks.loc["2014-12-26", "last_common_date"], pd.Timestamp("2014-12-24"))
        for freq, expected in [("weekly", (509, 496, 508)), ("monthly", (118, 115, 117))]:
            frame = self.marks[self.marks.frequency == freq]
            self.assertEqual((len(frame), frame.exact_pair.sum(), frame.common_pair.sum()), expected)
            self.assertFalse(frame.iloc[0].common_pair)
            self.assertTrue((frame.last_common_date <= frame.scheduled_date).all())

    def test_raw_tampering_is_detected_before_parsing(self):
        with tempfile.TemporaryDirectory() as dest:
            fake = Path(dest) / "fx.csv"
            fake.write_bytes(b"changed")
            with patch.dict(data.RAW, early_fx=fake), self.assertRaisesRegex(ValueError, "snapshot"):
                data.fx_panel()

    def test_fails_if_a_public_table_changes(self):
        with self.assertRaisesRegex(ValueError, "differ"):
            data.verify({data.SAMPLE: b"modified"})

    def test_demo_cannot_be_passed_off_as_market_data(self):
        with self.assertRaisesRegex(ValueError, "Synthetic"):
            data.panel(data.read_prices(data.SAMPLE), self.daily, "build")

    def test_reject_incomplete_or_bad_prices(self):
        prices = data.synthetic(self.daily.index)
        for bad in (prices.iloc[:-1], prices.iloc[::-1], prices.assign(IEF=np.nan),
                    prices.assign(AGG=0), prices.assign(BIL=np.inf)):
            with self.assertRaises(ValueError):
                data.panel(bad, self.daily, "build")

    def test_untouched_local_files_on_repeat_and_conflict(self):
        with tempfile.TemporaryDirectory() as dest:
            target = Path(dest) / "run"
            for _ in range(2):
                data.save_local(target, {"panel.csv": b"before"})
            with self.assertRaises(ValueError):
                data.save_local(target, {"panel.csv": b"changed"})
            self.assertEqual((target / "panel.csv").read_bytes(), b"before")

    def test_demo_and_rebuild_cli_need_no_download(self):
        with (tempfile.TemporaryDirectory() as dest, patch.object(data, "LOCAL", Path(dest)),
              patch.object(data, "download", side_effect=AssertionError), redirect_stdout(io.StringIO())):
            data.main(["verify"])
            data.main(["rebuild"])
            data.main(["demo"])
            data.main(["demo"])
            for path in (data.SAMPLE, data.PUBLIC / "fx_daily.csv", data.PUBLIC / "endpoints.csv"):
                self.assertEqual((Path(dest) / "rebuilt" / path.name).read_bytes(), path.read_bytes())
            meta = json.loads((Path(dest) / "demo/manifest.json").read_text())
            demo = (Path(dest) / "demo/panel.csv").read_bytes()
            self.assertTrue(meta["synthetic_etf"])
            self.assertEqual(meta["panel_sha256"], sha256(demo).hexdigest())
            self.assertEqual(len(demo.splitlines()), 2459)

    def test_download_csv_round_trip_preserves_last_float_digit(self):
        # Two modes must produce the same observations even for awkward decimal prices.
        prices = data.synthetic(self.daily.index).assign(IEF=71.41355895996094)
        with (tempfile.TemporaryDirectory() as dest, patch.object(data, "LOCAL", Path(dest)),
              patch.object(data, "download", return_value=prices), redirect_stdout(io.StringIO())):
            data.local_panel("download", self.daily, None)
            csv = next(Path(dest).glob("download-*/prices.csv"))
            data.local_panel("build", self.daily, csv)
            a, b = [next(Path(dest).glob(mode + "-*/panel.csv")).read_bytes()
                    for mode in ["download", "build"]]
            self.assertEqual(a.replace(b",download,", b",build,"), b)

    def test_download_failure_is_explicit(self):
        with patch("yfinance.download", return_value=pd.DataFrame()):
            with self.assertRaisesRegex(ValueError, "download failed"):
                data.download()
