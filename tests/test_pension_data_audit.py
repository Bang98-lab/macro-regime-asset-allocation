import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO

import numpy as np
import pandas as pd

import pension_data_audit as audit


class PensionAuditTests(unittest.TestCase):
    def test_missing_friday_does_not_bridge_two_weeks(self):
        sessions = pd.to_datetime(["2017-11-03", "2017-11-09", "2017-11-10", "2017-11-17"])
        out = audit.endpoints(sessions, sessions.delete(2), "W-FRI")
        self.assertEqual((out["scheduled"], out["exact_date"]), (3, 2))
        self.assertEqual((out["consecutive_pairs"], out["common_pairs"]), (0, 2))
        self.assertEqual(out["exceptions"][0]["last_common"], "2017-11-09")

    def test_no_future_or_prior_period_substitution(self):
        dates = pd.to_datetime(["2016-12-30", "2017-01-31", "2017-02-01"])
        out = audit.endpoints(dates, dates.delete(1), "M")
        self.assertIsNone(out["exceptions"][0]["last_common"])
        self.assertEqual(out["common_pairs"], 0)

    def test_friday_holiday_uses_final_session(self):
        dates = pd.to_datetime(["2017-04-07", "2017-04-13"])
        out = audit.endpoints(dates, dates, "W-FRI")
        self.assertEqual(out["consecutive_pairs"], 1)
        self.assertEqual(out["exceptions"], [])

    def test_input_guards_and_missing_markers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fx.csv"
            for bad in ["2018-01-01,1", "2016-01-01,1\n2016-01-01,2",
                        "2016-01-02,1\n2016-01-01,2", "2016-01-01,error"]:
                path.write_text("date,DEXKOUS\n" + bad)
                with self.assertRaises(ValueError):
                    audit.read_quotes(path, ["DEXKOUS"], audit.SPLIT, audit.END)
            path.write_text("date,DEXKOUS\n2016-01-01,.\n2016-01-04,\n2016-01-05,1")
            self.assertEqual(audit.read_quotes(path, ["DEXKOUS"], audit.SPLIT,
                                               audit.END).DEXKOUS.isna().sum(), 2)
            with self.assertRaises(ValueError):
                audit.read_quotes(path, audit.ASSETS, audit.SPLIT, audit.END)

    def test_invalid_quotes_and_incomplete_sessions(self):
        dates = pd.date_range("2016-11-09", periods=3)
        p = pd.DataFrame(1., index=dates, columns=audit.ASSETS)
        f = pd.Series(1000., index=dates)
        for bad in (0., -1., np.inf, np.nan):
            with self.assertRaises(ValueError):
                audit.validate(p.assign(IEF=bad), f, dates)
            with self.assertRaises(ValueError):
                audit.validate(p, f * bad, dates)
        with self.assertRaises(ValueError):
            audit.validate(p.iloc[1:], f, dates)

    def test_overlap_checks_missingness_and_reports_differences(self):
        dates = pd.date_range("2009-12-01", periods=2)
        a = pd.DataFrame({"x": [100.0001, 101.]}, index=dates)
        b = pd.DataFrame({"x": [100., 101.]}, index=dates)
        self.assertAlmostEqual(audit.overlap(a, b)["max_relative_gap_ppm"]["x"], 1.)
        for invalid in (b.iloc[1:], b.assign(x=np.nan)):
            with self.assertRaises(ValueError):
                audit.overlap(a, invalid)

    def test_two_snapshots_count_overlap_once(self):
        with tempfile.TemporaryDirectory() as folder:
            early, late = Path(folder) / "early", Path(folder) / "late"
            sessions = pd.to_datetime(["2009-11-30", "2009-12-01", "2009-12-31", "2010-01-04"])
            for loc, dates, name in [(early, sessions[:3], "etf"), (late, sessions[1:], "prices")]:
                loc.mkdir()
                pd.DataFrame(1., index=dates, columns=audit.ASSETS[::-1]).to_csv(loc / (name + ".csv"))
                pd.DataFrame({"DEXKOUS": 1000.}, index=dates).to_csv(loc / "fx.csv")
            with patch.object(audit.xc, "get_calendar") as calendar:
                calendar.return_value.sessions = sessions
                result = audit.audit(early, late)
            self.assertEqual(result["sessions"], 4)
            self.assertEqual(result["same_date_fx"], 4)
            self.assertEqual(result["overlap_etf"]["rows"], 2)
            self.assertEqual(result["monthly"]["consecutive_pairs"], 2)
            self.assertEqual(len(result["sha256"]), 4)

    def test_prepare_refuses_existing_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                audit.prepare(Path("data/local/design"), Path(folder))

    def test_optional_download_round_trip_with_mocked_sources(self):
        with tempfile.TemporaryDirectory() as folder:
            dates = pd.to_datetime(["2010-01-04", "2010-01-05"])
            prices = pd.DataFrame(1., index=dates, columns=audit.ASSETS)
            spot = pd.Series([1000., 1100.], index=dates, name="DEXKOUS")
            target = Path(folder) / "late"
            with patch.object(audit, "prepare_early_snapshot") as early, patch.object(
                audit, "download_late_snapshot", return_value=(prices, spot)
            ):
                audit.prepare(Path("data/local/design"), target)
                early.assert_called_once_with(audit.EARLY_CACHE)
            for name, expected in (("prices", prices), ("fx", spot.to_frame())):
                got = audit.read_quotes(target / (name + ".csv"), list(expected.columns),
                                        audit.SPLIT, audit.END)
                pd.testing.assert_frame_equal(got, expected)

    def test_early_snapshot_acquires_and_reuses_cache(self):
        dates = pd.to_datetime(["2009-12-01"])
        prices = pd.DataFrame(100., index=dates, columns=audit.ASSETS)
        vendor = pd.concat({"Adj Close": prices}, axis=1)
        contents = b"observation_date,DEXKOUS\n2009-12-01,1150\n"
        with tempfile.TemporaryDirectory() as folder:
            early = Path(folder) / "early"
            with patch("yfinance.download", return_value=vendor) as get_prices, \
                 patch.object(audit, "urlopen", return_value=BytesIO(contents)) as get_fx:
                audit.prepare_early_snapshot(early)
                audit.prepare_early_snapshot(early)
                get_prices.assert_called_once_with(
                    audit.ASSETS, start="2008-03-01", end="2010-01-01",
                    auto_adjust=False, threads=False, progress=False, ignore_tz=True)
                get_fx.assert_called_once_with(audit.EARLY_FX_URL, timeout=90)
                self.assertEqual((early / "fx.csv").read_bytes(), contents)
                got = audit.read_quotes(early / "etf.csv", audit.ASSETS,
                                        "2008-03-01", "2009-12-31")
                pd.testing.assert_frame_equal(got, prices)

    def test_late_snapshot_keeps_adjusted_prices_in_asset_order(self):
        dates = pd.to_datetime(["2010-01-04"])
        prices = pd.DataFrame([list(range(100, 105))], index=dates, columns=audit.ASSETS[::-1])
        vendor = pd.concat({"Adj Close": prices}, axis=1)
        spot = pd.Series([1150.], index=dates, name="DEXKOUS")
        with patch("yfinance.download", return_value=vendor) as get_prices, \
             patch.object(audit.pd, "read_csv", return_value=spot.to_frame()) as get_fx:
            got, fx = audit.download_late_snapshot()
            get_prices.assert_called_once_with(
                audit.ASSETS, start="2009-12-01", end="2018-01-01", interval="1d",
                auto_adjust=False, threads=False, progress=False,
                ignore_tz=True, group_by="column")
            get_fx.assert_called_once_with(audit.LATE_FX_URL, index_col=0,
                                           parse_dates=[0], na_values=["."])
            pd.testing.assert_frame_equal(got, prices.loc[:, audit.ASSETS])
            pd.testing.assert_series_equal(fx, spot)
