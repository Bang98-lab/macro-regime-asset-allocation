"""Step 4. Check development inputs and endpoints only. Never compute returns."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import exchange_calendars as xc
import numpy as np
import pandas as pd

ASSETS = ["ACWI", "AGG", "IEF", "GLD", "BIL"]
START, SPLIT, EARLY_END, END = "2008-03-31", "2009-12-01", "2009-12-31", "2017-12-31"


def read_quotes(path, columns, first, last):
    frame = pd.read_csv(path, index_col=0, na_values=[".", ""], keep_default_na=False,
                        float_precision="round_trip")
    if set(frame.columns) != set(columns):
        raise ValueError(f"Unexpected columns in {path.name}")
    frame.index = pd.to_datetime(frame.index, format="%Y-%m-%d", errors="raise")
    dates = frame.index
    if dates.hasnans or dates.has_duplicates or not dates.is_monotonic_increasing:
        raise ValueError(f"Invalid, duplicate or unsorted dates in {path.name}")
    if dates.empty or dates.min() < pd.Timestamp(first) or dates.max() > pd.Timestamp(last):
        raise ValueError(f"Outside development window in {path.name}")
    return frame.loc[START:, columns].astype(float)


def validate(prices, fx, sessions):
    if not prices.index.equals(sessions) or not np.isfinite(prices.values).all():
        raise ValueError("ETF dates or prices incomplete")
    if (prices <= 0).any().any():
        raise ValueError("Non-positive ETF price")
    spot = fx.dropna()
    if spot.empty or not np.isfinite(spot).all() or (spot <= 0).any():
        raise ValueError("Invalid USD/KRW observations")


def overlap(left, right):
    # Compare prices at matched timestamps only. Never splice two price levels.
    a, b = left.loc[SPLIT:EARLY_END], right.loc[SPLIT:EARLY_END]
    if a.empty or not a.index.equals(b.index) or not a.isna().equals(b.isna()):
        raise ValueError("Inconsistent December 2009 overlap")
    if a.count().min() == 0:
        raise ValueError("No comparable December observations")
    delta = ((a - b).abs() / b).max() * 1_000_000
    return {"rows": len(a), "comparable": a.count().to_dict(),
            "max_relative_gap_ppm": delta.round(6).to_dict()}


def endpoint_grid(sessions, observed, freq):
    # W-FRI includes holiday-shortened weeks. Never bridge a missing endpoint.
    labels = sessions.to_period(freq)
    grid = pd.period_range(labels[0], labels[-1], freq=freq)
    last = sessions.to_series().groupby(labels).last().reindex(grid)
    common = sessions[sessions.isin(observed)]
    aligned = common.to_series().groupby(common.to_period(freq)).last().reindex(grid)
    good = last.isin(observed) & last.notna()
    common_good = aligned.notna()
    return pd.DataFrame({
        "scheduled_date": last, "last_common_date": aligned, "has_fx": good,
        "exact_pair": good & good.shift(fill_value=False),
        "common_pair": common_good & common_good.shift(fill_value=False),
    })


def endpoints(sessions, observed, freq):
    table = endpoint_grid(sessions, observed, freq)
    last, aligned = table.scheduled_date, table.last_common_date
    missing = last[~table.has_fx]
    return {
        "scheduled": len(table), "exact_date": int(table.has_fx.sum()),
        "consecutive_pairs": int(table.exact_pair.sum()),
        "within_period_common": int(aligned.notna().sum()),
        "common_pairs": int(table.common_pair.sum()),
        "exceptions": [
            {"period": str(label),
             "scheduled": None if pd.isna(end) else str(end.date()),
             "last_common": None if pd.isna(aligned[label]) else str(aligned[label].date())}
            for label, end in missing.items()
        ],
    }


def audit(early, late):
    paths = {"early_etf": early / "etf.csv", "early_fx": early / "fx.csv",
             "late_etf": late / "prices.csv", "late_fx": late / "fx.csv"}
    return audit_files(paths)


def audit_files(paths):
    """Keep private price files separate from the two public FX snapshots."""
    sessions = xc.get_calendar("XNYS", start=START, end=END).sessions
    prices, rates = [], []
    for key, first, last in (("early", "2008-03-01", EARLY_END), ("late", SPLIT, END)):
        p = read_quotes(paths[key + "_etf"], ASSETS, first, last)
        f = read_quotes(paths[key + "_fx"], ["DEXKOUS"], first, last)
        validate(p, f.DEXKOUS, sessions[(sessions >= first) & (sessions <= last)])
        prices.append(p)
        rates.append(f)
    etf_check, fx_check = overlap(*prices), overlap(*rates)
    # Union of dates is safe only after both overlapping missingness masks agree.
    observed = rates[0].dropna().index.union(rates[1].dropna().index)
    return {
        "window": [START, END], "calendar": "XNYS",
        "sha256": {k: hashlib.sha256(p.read_bytes()).hexdigest() for k, p in paths.items()},
        "sessions": len(sessions), "same_date_fx": len(sessions.intersection(observed)),
        "overlap_etf": etf_check, "overlap_fx": fx_check,
        "weekly": endpoints(sessions, observed, "W-FRI"),
        "monthly": endpoints(sessions, observed, "M"),
    }


# Optional split-snapshot acquisition for repeating the historical data audit.
# The final development and holdout studies use pension_data.py and
# pension_holdout.py; neither depends on the archived macro/pilot research.
EARLY_CACHE = Path("data/local/design")
EARLY_FX_URL = ("https://fred.stlouisfed.org/graph/fredgraph.csv?"
                "id=DEXKOUS&cosd=2008-03-01&coed=2009-12-31")
LATE_FX_URL = ("https://fred.stlouisfed.org/graph/fredgraph.csv?"
               "id=DEXKOUS&cosd=2009-12-01&coed=2017-12-31")


def prepare_early_snapshot(early):
    import yfinance as yf

    early.mkdir(parents=True, exist_ok=True)
    price_path = early / "etf.csv"
    fx_path = early / "fx.csv"
    if not price_path.exists():
        prices = yf.download(ASSETS, start="2008-03-01", end="2010-01-01",
                             auto_adjust=False, threads=False, progress=False, ignore_tz=True)
        prices["Adj Close"].to_csv(price_path)
    # Validate the cache can be parsed, as in the original acquisition routine.
    pd.read_csv(price_path, index_col=0, parse_dates=True)
    if not fx_path.exists():
        with urlopen(EARLY_FX_URL, timeout=90) as response:
            fx_path.write_bytes(response.read())
    pd.read_csv(fx_path, index_col=0, parse_dates=True, na_values=["."])


def download_late_snapshot():
    import yfinance as yf

    daily = yf.download(ASSETS, start="2009-12-01", end="2018-01-01", interval="1d",
                        auto_adjust=False, threads=False, progress=False,
                        ignore_tz=True, group_by="column")
    if daily.empty or "Adj Close" not in daily:
        raise RuntimeError("Yahoo Finance에서 수정종가를 받지 못했습니다.")
    prices = daily["Adj Close"].loc[:, ASSETS]
    fx = pd.read_csv(LATE_FX_URL, index_col=0, parse_dates=[0], na_values=["."])
    return prices, fx["DEXKOUS"]


def prepare(early, late):
    """Optional acquisition for a fresh checkout using the historical conventions."""
    if early != EARLY_CACHE or late.exists():
        raise ValueError("Use default early cache and a new late directory")
    prepare_early_snapshot(early)  # reuses earlier files if present
    prices, fx = download_late_snapshot()
    late.mkdir(parents=True, exist_ok=False)
    prices.to_csv(late / "prices.csv")
    fx.to_csv(late / "fx.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("late", type=Path, help="Directory containing prices.csv and fx.csv")
    parser.add_argument("--early", type=Path, default=Path("data/local/design"))
    parser.add_argument("--prepare", action="store_true", help="Fetch missing development data")
    args = parser.parse_args()
    if args.prepare:
        prepare(args.early, args.late)
    print(json.dumps(audit(args.early, args.late), indent=2, allow_nan=False))
