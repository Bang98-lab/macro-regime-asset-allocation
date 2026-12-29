"""Build Step 4 inputs without estimating returns. Run from the repository root."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import exchange_calendars as xc
import numpy as np
import pandas as pd

import pension_data_audit as audit

RAW = {"early_fx": Path("data/raw/early/fx.csv"), "late_fx": Path("data/raw/late/fx.csv")}
PUBLIC = Path("data/processed")
SAMPLE = Path("data/examples/synthetic_etf.csv")
REFERENCE = Path("docs/pension/04_coverage.json")
LOCAL = Path("data/local/step04")


def as_csv(frame, **kwargs):
    return frame.to_csv(index=False, lineterminator="\n", date_format="%Y-%m-%d",
                        **kwargs).encode("utf-8")


def reference():
    return json.loads(REFERENCE.read_text(encoding="utf-8"))


def fx_panel():
    """The overlap is a consistency check. Keep one observation per session."""
    ref = reference()
    for key, path in RAW.items():
        if sha256(path.read_bytes()).hexdigest() != ref["sha256"][key]:
            raise ValueError(f"Changed snapshot {path}. Restore the original file (LF).")
    early = audit.read_quotes(RAW["early_fx"], ["DEXKOUS"], "2008-03-01", audit.EARLY_END)
    late = audit.read_quotes(RAW["late_fx"], ["DEXKOUS"], audit.SPLIT, audit.END)
    if audit.overlap(early, late) != ref["overlap_fx"]:
        raise ValueError("FX overlap differs from archived audit")
    rates = pd.concat([early.loc[early.index < audit.SPLIT], late]).DEXKOUS
    dates = xc.get_calendar("XNYS", start=audit.START, end=audit.END).sessions
    daily = rates.reindex(dates).rename("krw_per_usd").to_frame()
    daily.index.name = "date"
    daily["has_fx"] = daily.krw_per_usd.notna()
    if (len(daily), int(daily.has_fx.sum())) != (ref["sessions"], ref["same_date_fx"]):
        raise ValueError("Daily coverage differs from archived audit")

    observed = dates[daily.has_fx]
    blocks = []
    for label, freq in (("weekly", "W-FRI"), ("monthly", "M")):
        if audit.endpoints(dates, observed, freq) != ref[label]:
            raise ValueError(f"{label} calendar differs from archived audit")
        block = audit.endpoint_grid(dates, observed, freq)
        block.insert(0, "period", block.index.astype(str))
        block.insert(0, "frequency", label)
        blocks.append(block)
    return daily, pd.concat(blocks, ignore_index=True)


def synthetic(dates):
    """Deterministic, invented prices for checking joins. No market calibration."""
    t = np.arange(len(dates))
    cents = {asset: 10000 + 500 * i + (t * (i + 2)) % 307
             for i, asset in enumerate(audit.ASSETS)}
    return (pd.DataFrame(cents, index=dates) / 100).rename_axis("Date")


def public_files(daily, marks):
    return {
        PUBLIC / "fx_daily.csv": as_csv(daily.reset_index(), float_format="%.2f"),
        PUBLIC / "endpoints.csv": as_csv(marks),
        SAMPLE: as_csv(synthetic(daily.index).reset_index(), float_format="%.2f"),
    }


def verify(files):
    for path, expected in files.items():
        if path.read_bytes() != expected:
            raise ValueError(f"Rebuilt data differ from {path}. Check line endings and versions.")


def download():
    """Optional single-vintage input, only for users authorized to access the data."""
    import yfinance as yf

    try:
        quotes = yf.download(audit.ASSETS, start=audit.START, end="2018-01-01",
                             interval="1d", auto_adjust=False, threads=False,
                             progress=False, ignore_tz=True, group_by="column", timeout=20)
        if quotes.empty or "Adj Close" not in quotes:
            raise ValueError("No adjusted prices")
        return quotes["Adj Close"].loc[:, audit.ASSETS].rename_axis("Date")
    except Exception as error:
        raise ValueError("ETF download failed. Use 'build FILE' with a permitted CSV "
                         "or 'demo' for the offline example.") from error


def read_prices(path):
    frame = audit.read_quotes(path, audit.ASSETS, audit.START, audit.END)
    if frame.index.name != "Date":
        raise ValueError("First column must be Date")
    return frame


def panel(prices, daily, mode):
    audit.validate(prices, daily.krw_per_usd, daily.index)
    if mode != "demo" and prices.equals(synthetic(daily.index)):
        raise ValueError("Synthetic example detected. Use 'demo'.")
    joined = prices.rename_axis("date").join(daily, validate="one_to_one")
    joined.insert(0, "source", mode)
    return joined.reset_index()


def save_local(target, files):
    """Reuse identical outputs, without overwriting a different run or user edits."""
    if target.exists():
        verify({target / name: content for name, content in files.items()})
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        work = Path(tmp) / "stage"
        work.mkdir()
        for name, content in files.items():
            (work / name).write_bytes(content)
        work.rename(target)


def local_panel(mode, daily, path):
    if mode == "download":
        prices = download()
        raw = as_csv(prices.reset_index())
    else:
        path = SAMPLE if mode == "demo" else path
        prices = read_prices(path)
        raw = path.read_bytes()
    joined = panel(prices, daily, mode)
    digest = sha256(raw).hexdigest()
    target = LOCAL / ("demo" if mode == "demo" else f"{mode}-{digest[:12]}")
    data = as_csv(joined)
    meta = {"source": mode, "synthetic_etf": mode == "demo", "rows": len(joined),
            "prices_sha256": digest, "panel_sha256": sha256(data).hexdigest(),
            "fx_sha256": {k: reference()["sha256"][k] for k in RAW}}
    files = {"panel.csv": data, "manifest.json": (json.dumps(meta, indent=2) + "\n").encode()}
    if mode == "download":
        files["prices.csv"] = raw
    save_local(target, files)
    print(f"OK {mode} | rows={len(joined)} | synthetic_etf={meta['synthetic_etf']} | "
          f"{(target / 'panel.csv').as_posix()}")

    return target


def exact_inputs(prices, daily, marks):
    """Keep only observed levels. Pair consecutive scheduled dates before filtering."""
    levels = panel(prices, daily, "download").set_index("date")
    levels = levels.loc[:, [*audit.ASSETS, "krw_per_usd"]]
    observed = levels.dropna()
    if not observed.index.equals(daily.index[daily.has_fx]):
        raise ValueError("Unexpected complete dates")
    tables = {"daily.csv": observed.assign(
        session_number=levels.index.get_indexer(observed.index) + 1).reset_index()}
    for freq in ("weekly", "monthly"):
        grid = marks.loc[marks.frequency == freq].reset_index(drop=True)
        dates = grid.scheduled_date
        first, last = dates.shift(), dates
        mask = first.isin(observed.index) & last.isin(observed.index)
        if not mask.equals(grid.exact_pair):
            raise ValueError(f"Unexpected {freq} endpoints")
        pair = pd.DataFrame({"start_date": first[mask], "end_date": last[mask]})
        for side in ("start", "end"):
            pair = pair.join(observed.add_prefix(side + "_"), on=side + "_date",
                             validate="one_to_one")
        if pair.isna().any().any() or not (pair.start_date < pair.end_date).all():
            raise ValueError(f"Invalid {freq} input")
        tables[f"{freq}_pairs.csv"] = pair
    return tables


def verified_download(folder, daily):
    """Check the original download against the recorded manifest and rebuilt join."""
    meta = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if meta.get("source") != "download" or meta.get("synthetic_etf") is not False:
        raise ValueError("Expected a real ETF download directory")
    raw = folder / "prices.csv"
    digest = sha256(raw.read_bytes()).hexdigest()
    if (meta.get("prices_sha256") != digest or meta.get("rows") != len(daily)
            or meta.get("fx_sha256") != {k: reference()["sha256"][k] for k in RAW}):
        raise ValueError("Input manifest mismatch")
    prices = read_prices(raw)
    rebuilt = as_csv(panel(prices, daily, "download"))
    if meta.get("panel_sha256") != sha256(rebuilt).hexdigest():
        raise ValueError("Panel digest mismatch")
    verify({folder / "panel.csv": rebuilt})
    return prices, meta, digest


def export_inputs(folder, daily, marks):
    prices, meta, digest = verified_download(folder, daily)
    tables = exact_inputs(prices, daily, marks)
    files = {name: as_csv(frame) for name, frame in tables.items()}
    summary = {
        "scope": "RQ1/RQ2 only, unhedged valuation inputs, no returns",
        "fx": "Federal Reserve Board H.10 via FRED, DEXKOUS, KRW per USD, New York noon",
        "etf": "Yahoo Finance via yfinance, USD adjusted close",
        "calendar": "XNYS, Friday week end or calendar month end, exact dates only",
        "source_manifest": meta,
        "files": {name: {"rows": len(tables[name]), "sha256": sha256(blob).hexdigest()}
                  for name, blob in files.items()},
    }
    files["checks.json"] = (json.dumps(summary, indent=2) + "\n").encode()
    dest = LOCAL / f"inputs-{digest[:12]}"
    save_local(dest, files)
    print("OK inputs | " + " | ".join(f"{k}={len(v)}" for k, v in tables.items())
          + " | " + dest.as_posix())


def rebalance_tables(prices, daily, marks):
    """Keep every US session for trades. FX is only for KRW reporting."""
    sessions = panel(prices, daily, "download").drop(columns="source")
    dates = sessions.date
    monthly = marks[marks.frequency == "monthly"].reset_index(drop=True)
    ends = monthly.scheduled_date
    if (not ends.equals(dates.groupby(dates.dt.to_period("M")).last().reset_index(drop=True))
            or not daily.has_fx.iloc[[0, -1]].all()):
        raise ValueError("Invalid session boundaries")
    # Initial allocation at the first close. The terminal close has no next fill.
    review = dates.isin(ends.iloc[1:-1])
    sessions["monthly_review"] = review
    sessions["quarterly_review"] = review & dates.dt.month.isin([3, 6, 9, 12])
    sessions["possible_fill"] = review.shift(1, fill_value=False)
    calendar = sessions.loc[review, ["date", "quarterly_review", "has_fx"]].copy()
    calendar.columns = ["review_date", "quarterly_review", "review_has_fx"]
    calendar["next_close"] = dates.shift(-1)[review]
    calendar["fill_has_fx"] = sessions.has_fx.shift(-1)[review].astype(bool)
    if (calendar.isna().any().any()
            or not (calendar.next_close > calendar.review_date).all()
            or not calendar.next_close.is_unique):
        raise ValueError("Invalid trade timing")
    return {"sessions.csv": sessions, "review_calendar.csv": calendar}


def export_rebalance(folder, daily, marks):
    prices, meta, digest = verified_download(folder, daily)
    tables = rebalance_tables(prices, daily, marks)
    sessions, calendar = tables["sessions.csv"], tables["review_calendar.csv"]
    files = {k: as_csv(v) for k, v in tables.items()}
    summary = {
        "scope": "RQ3 development inputs only. No strategy results.",
        "etf": "Yahoo Finance via yfinance, USD adjusted close",
        "fx": "Federal Reserve Board H.10 via FRED, DEXKOUS, KRW per USD, New York noon",
        "source_manifest": meta,
        "start": str(sessions.date.iloc[0].date()),
        "end": str(sessions.date.iloc[-1].date()),
        "sessions": len(sessions),
        "krw_marks": int(sessions.has_fx.sum()),
        "monthly_reviews": len(calendar),
        "quarterly_reviews": int(calendar.quarterly_review.sum()),
        "missing_review_fx": calendar.loc[~calendar.review_has_fx, "review_date"]
                                      .dt.strftime("%Y-%m-%d").tolist(),
        "missing_fill_fx": calendar.loc[~calendar.fill_has_fx, "next_close"]
                                    .dt.strftime("%Y-%m-%d").tolist(),
        "files": {name: {"rows": len(tables[name]), "sha256": sha256(blob).hexdigest()}
                  for name, blob in files.items()},
    }
    files["checks.json"] = (json.dumps(summary, indent=2) + "\n").encode()
    dest = LOCAL / f"rebalance-{digest[:12]}"
    save_local(dest, files)
    print(f"OK rebalance | sessions={len(sessions)} | reviews={len(calendar)} | "
          f"quarterly={summary['quarterly_reviews']} | {dest.as_posix()}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    commands.add_parser("verify", help="Reproduce and compare public CSVs offline")
    commands.add_parser("rebuild", help="Write regenerated public tables under data/local")
    commands.add_parser("demo", help="Join synthetic ETF prices to public FX offline")
    commands.add_parser("download", help="Request permitted ETF history online via yfinance")
    commands.add_parser("build", help="Load a single adjusted-price CSV").add_argument(
        "prices", type=Path)
    commands.add_parser("inputs", help="Export unhedged exact-date data").add_argument(
        "folder", type=Path, nargs="?", help="Existing download folder, otherwise request data")
    commands.add_parser("rebalance", help="Prepare all sessions and next-close calendar").add_argument(
        "folder", type=Path, help="Existing download directory")
    old = commands.add_parser("archive", help="Verify two original private ETF snapshots")
    old.add_argument("early", type=Path)
    old.add_argument("late", type=Path)
    args = parser.parse_args(argv)
    daily, marks = fx_panel()
    files = public_files(daily, marks)
    if args.mode == "rebuild":
        target = LOCAL / "rebuilt"
        save_local(target, {path.name: data for path, data in files.items()})
        print(f"OK rebuild | {target.as_posix()}")
        return
    verify(files)
    if args.mode == "verify":
        counts = marks.groupby("frequency").exact_pair.sum()
        print(f"OK verify | sessions={len(daily)} | same_date_fx={daily.has_fx.sum()} | "
              f"weekly_pairs={counts['weekly']} | monthly_pairs={counts['monthly']}")
    elif args.mode == "inputs":
        folder = args.folder or local_panel("download", daily, None)
        export_inputs(folder, daily, marks)
    elif args.mode == "rebalance":
        export_rebalance(args.folder, daily, marks)
    elif args.mode == "archive":
        result = audit.audit_files(dict(RAW, early_etf=args.early, late_etf=args.late))
        if result != reference():
            raise ValueError("Not the original two snapshots. Use 'build' for one new file.")
        print("OK archive | full 04_coverage.json including all four hashes matched")
    else:
        local_panel(args.mode, daily, getattr(args, "prices", None))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, ImportError) as exc:
        print(f"ERROR | {exc}", file=sys.stderr)
        sys.exit(1)
