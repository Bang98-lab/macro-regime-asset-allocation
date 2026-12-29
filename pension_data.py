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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    commands.add_parser("verify", help="Reproduce and compare public CSVs offline")
    commands.add_parser("rebuild", help="Write regenerated public tables under data/local")
    commands.add_parser("demo", help="Join synthetic ETF prices to public FX offline")
    commands.add_parser("download", help="Request permitted ETF history online via yfinance")
    commands.add_parser("build", help="Load a single adjusted-price CSV").add_argument(
        "prices", type=Path)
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
