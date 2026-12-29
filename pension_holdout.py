"""2018-2025 holdout. The only thresholds allowed are the published Step 6 values.

Run from the repository root. 'verify' uses no proprietary inputs or network.
'download' never runs the analysis. 'run' accepts one intact price snapshot.
"""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

import exchange_calendars as xc
import numpy as np
import pandas as pd

import pension_crosscheck as independent
import pension_data as data
import pension_development as dev
import pension_evaluation as ev
import pension_protocol as protocol
from pension_development import close, require, json_bytes, DOC, ASSETS

LOCAL = Path("data/local/step07")
FX = Path("data/raw/holdout/fx.csv")
META = DOC / "07_inputs.json"
CALIBRATION = DOC / "06_calibration.json"
CAL_SHA = "251f91a817fcfe1800158d75b530866e690fb1b42293dc60189a5d526b160695"
H = protocol.SPEC["holdout"]
START = H["anchor"]
END = pd.Period(H["last_month"], freq="M").end_time.normalize()
FX_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2017-12-29&coed=2025-12-31"


def digest(content):
    return sha256(content).hexdigest()


def fixed_cutoffs(path=CALIBRATION):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    require(digest(raw) == CAL_SHA, "Development cutoffs changed. Restore 06_calibration.json")
    cal = json.loads(raw)
    require(cal["sample"] == "development" and cal["end"] == START
            and cal["sessions_sha256"] == dev.DEV["session_file_sha256"], "Wrong training snapshot")
    return cal["cutoffs"]


def reference():
    return json.loads(META.read_text(encoding="utf-8"))


def panel_fx():
    """Verify the source, the overlap day and the entire XNYS grid."""
    raw = FX.read_bytes()
    require(digest(raw) == reference()["fx_sha256"], "FX snapshot differs")
    frame = pd.read_csv(io.BytesIO(raw), parse_dates=["observation_date"], index_col=0)
    require(list(frame.columns) == ["DEXKOUS"] and
            frame.index.equals(pd.bdate_range(START, END)), "Unexpected FRED dates or columns")
    calendar = xc.get_calendar("XNYS", start=START, end=END).sessions
    fx = frame.DEXKOUS.reindex(calendar).rename("krw_per_usd")
    previous = pd.read_csv(data.RAW["late_fx"]).iloc[-1]
    require(str(previous.iloc[0]) == START and previous.iloc[1] == fx.iloc[0], "FX anchor mismatch")
    require(fx.notna().iloc[[0, -1]].all() and np.isfinite(fx.dropna()).all() and
            fx.dropna().gt(0).all(), "Invalid FX input")
    return fx.rename_axis("date")


def calendar_audit(fx):
    result = dict(sessions=len(fx), krw_marks=int(fx.notna().sum()),
                  missing_fx=fx[fx.isna()].index.strftime("%Y-%m-%d").tolist())
    for key, freq in (("weekly", "W-FRI"), ("monthly", "M")):
        end = fx.index[~fx.index.to_period(freq).duplicated(keep="last")]
        if key == "weekly":
            end = end[end <= pd.Timestamp(H["last_week_ending"])]
        good = fx.loc[end].notna().to_numpy()
        result[key] = dict(pairs=len(end)-1, valid=int((good[1:] & good[:-1]).sum()),
                           first=dev.date_text(end[0]), last=dev.date_text(end[-1]),
                           missing=end[~good].strftime("%Y-%m-%d").tolist())
    return result


def verify():
    ev.check_protocol()
    fixed_cutoffs()
    fx = panel_fx()
    require(calendar_audit(fx) == reference()["calendar"], "Calendar or FX coverage changed")
    return fx


def read_prices(raw, dates):
    df = pd.read_csv(io.BytesIO(raw), parse_dates=["Date"], index_col=0,
                     float_precision="round_trip")
    require(df.index.equals(dates) and list(df.columns) == ASSETS,
            "Expected the exact XNYS calendar and ordered USD ETF columns")
    require(np.isfinite(df.to_numpy(dtype=float)).all() and (df > 0).all().all(),
            "Invalid or missing adjusted close")
    return df


def download(fx):
    import yfinance as yf
    quotes = yf.download(ASSETS, start=START, end="2026-01-01", interval="1d",
                         auto_adjust=False, threads=False, progress=False,
                         ignore_tz=True, group_by="column", timeout=30)
    require(not quotes.empty and "Adj Close" in quotes, "Could not retrieve adjusted prices")
    df = quotes["Adj Close"].loc[:, ASSETS].rename_axis("Date")
    raw = data.as_csv(df.reset_index())
    read_prices(raw, fx.index)
    folder = LOCAL / ("download-" + digest(raw)[:12])
    data.save_local(folder, {"prices.csv": raw})
    print("OK download |", (folder / "prices.csv").as_posix(),
          "| matches reference =", digest(raw) == reference()["prices_sha256"])


def sessions(prices, fx):
    require(prices.index.equals(fx.index), "FX and ETF dates differ")
    s = prices.rename_axis("date").join(fx, validate="one_to_one").reset_index()
    days = pd.DatetimeIndex(s.date)
    s["has_fx"] = s.krw_per_usd.notna()
    s["monthly_review"] = ~days.to_period("M").duplicated(keep="last")
    s.loc[[0, len(s)-1], "monthly_review"] = False
    s["quarterly_review"] = s.monthly_review & days.month.isin([3, 6, 9, 12])
    s["possible_fill"] = s.monthly_review.shift(1, fill_value=False)
    return s


def grids(s):
    w = ev.scheduled_pairs(s, "W-FRI")
    m = ev.scheduled_pairs(s, "M")
    ev.confirm_calendar(w, m)
    common = ev.scheduled_pairs(s[s.has_fx], "W-FRI")
    require(len(common) == len(w) and common.valid_fx.all(), "Missing last common day")
    for key, grid in (("weekly", w), ("monthly", m)):
        expected = reference()["calendar"][key]
        require(dev.date_text(grid.end_date.iloc[-1]) == expected["last"] and
                grid.valid_fx.sum() == expected["valid"], "Unmatched " + key + " endpoints")
    return w, m, common


def exploratory(effects):
    """Post-analysis counts only. They do not select the primary weeks or policies."""
    s = effects.loc[effects.stress & effects.valid_fx].copy()
    local_gain = (s.bond + s.fx + s.cross) > 0
    effect = s.IEF_effect_bp
    rescued = (s.bond < 0) & local_gain
    counts = dict(positive_ief_krw=int(local_gain.sum()),
                  positive_ief_krw_but_larger_account_loss=int((local_gain & (effect < 0)).sum()),
                  negative_ief_usd=int((s.bond < 0).sum()),
                  negative_usd_positive_krw=int(rescued.sum()),
                  larger_loss_despite_reversal=int((rescued & (effect < 0)).sum()))
    for key, mask in (("smaller", effect > 0), ("larger", effect < 0)):
        counts[key + "_loss_mean_bp"] = float(effect[mask].mean()) if mask.any() else None
    return counts


def crosscheck(s, threshold, result, policies):
    """Independent ISO weeks and bisection. Exclude the last partial week only for RQ2."""
    rows = list(csv.DictReader(io.StringIO(data.as_csv(s).decode())))
    weeks = [row for row in rows if row["date"] <= H["last_week_ending"]]
    _, n, effect = independent.check_loss(weeks, cutoff=threshold)
    require(n == result["rq2"]["usable"], "Different selected weekly pairs")
    close(effect, result["rq2"]["mean_bp"], "Independent loss mismatch", tol=1e-9)
    for row in policies.itertuples():
        close(independent.net_cagr(rows, row.policy, row.cost_bp), row.cagr, "Independent CAGR mismatch")


def published_check(result, policies):
    dev.compare_summary(json.loads(json_bytes(result)),
                        json.loads((DOC / "07_results.json").read_text(encoding="utf-8")))
    table = pd.read_csv(DOC / "07_policies.csv")
    require(list(table.columns) == list(policies.columns), "Unexpected policy columns")
    dev.compare_summary(json.loads(policies.to_json(orient="records", double_precision=14)),
                        table.to_dict("records"))


def run(path, *, alternate=False, check=False):
    fx = verify()
    cut = fixed_cutoffs()
    raw = path.read_bytes()
    oid = digest(raw)
    same = oid == reference()["prices_sha256"]
    require(same or (alternate and not check),
            "ETF snapshot differs. Use --alternate for a separate replication only.")
    s = sessions(read_prices(raw, fx.index), fx)
    w, m, common = grids(s)
    result, effects, leave = dev.allocation(s, w, m, common, cut)
    metrics, table, books = dev.backtests(s, expected_months=int(m.valid_fx.sum()))
    sample = "holdout" if same else "alternate_holdout"
    result = dict(sample=sample, calibration_sha256=CAL_SHA, prices_sha256=oid,
                  fx_sha256=digest(FX.read_bytes()), start=START, end=dev.date_text(END),
                  **result, rq3=metrics, exploratory=exploratory(effects))
    crosscheck(s, cut["usd_week_10"], result, table)
    if check:
        published_check(result, table)
    files = {"07_results.json": json_bytes(result),
             "07_policies.csv": data.as_csv(table, float_format="%.12f"),
             "sessions.csv": data.as_csv(s), "weekly.csv": data.as_csv(w),
             "monthly.csv": data.as_csv(m), "weekly_common.csv": data.as_csv(common),
             "weekly_effects.csv": data.as_csv(effects), "leave_one_event.csv": data.as_csv(leave),
             "ledger_base.csv": data.as_csv(books)}
    dest = LOCAL / f"{sample}-{oid[:12]}"
    data.save_local(dest, files)
    print(f"OK {sample} | weeks={len(w)} | usable={result['rq2']['usable']} | "
          f"independent CAGR checks={len(table)} | {dest.as_posix()}")
    if check:
        print("OK published holdout aggregates match")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("verify", help="Offline source and calendar checks")
    commands.add_parser("download", help="Download all five adjusted ETF prices in one call")
    analyze = commands.add_parser("run", help="Evaluate the fixed rules on one snapshot")
    analyze.add_argument("prices", type=Path)
    mode = analyze.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Require published aggregate agreement")
    mode.add_argument("--alternate", action="store_true", help="Permit separate price vintages")
    args = parser.parse_args()
    try:
        if args.command == "run":
            run(args.prices, alternate=args.alternate, check=args.check)
        elif args.command == "verify":
            fx = verify()
            print(f"OK holdout inputs | sessions={len(fx)} | krw_marks={fx.notna().sum()}")
        else:
            download(verify())
    except (OSError, ValueError, KeyError, ArithmeticError, ImportError) as error:
        print(f"ERROR | {error}", file=sys.stderr)
        sys.exit(1)
