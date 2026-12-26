"""Month-end ALFRED snapshots for the 2010-17 development sample."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
from io import BytesIO
import time

import pandas as pd
import numpy as np

ROOT = Path("data/local/macro_dev")
DATES = pd.date_range("2009-12-31", "2017-11-30", freq="ME")
IDS = ("INDPRO", "CPIAUCSL")


def parse(raw, ticker, cutoff):
    df = pd.read_csv(BytesIO(raw), index_col=0, parse_dates=[0], na_values=["."])
    if list(df.columns) != [f"{ticker}_{cutoff:%Y%m%d}"]:
        raise ValueError("Wrong vintage or series")
    s = df.iloc[:, 0].dropna().astype(float)
    if s.empty or s.index.hasnans or s.index.max() > cutoff:
        raise ValueError("Invalid observation dates")
    s.index = s.index.to_period("M")
    if s.index.has_duplicates or not np.isfinite(s).all() or (s <= 0).any():
        raise ValueError("Invalid observations")
    return s


def fetch(pair):
    ticker, cutoff = pair
    path = ROOT / f"{ticker}_{cutoff:%Y%m%d}.csv"
    if path.exists():
        return parse(path.read_bytes(), ticker, cutoff)
    url = ("https://alfred.stlouisfed.org/graph/alfredgraph.csv"
           f"?id={ticker}&vintage_date={cutoff:%Y-%m-%d}&cosd=2008-01-01&coed={cutoff:%Y-%m-%d}")
    for attempt in range(3):
        try:
            with urlopen(url, timeout=35) as response:
                raw = response.read()
            s = parse(raw, ticker, cutoff)
            path.write_bytes(raw)
            return s
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def classify(g, i):
    if not np.isfinite([g, i]).all():
        raise ValueError("Missing signal")
    if g > 0:
        return "overheating" if i > 0 else "goldilocks"
    return "stagflation" if i > 0 else "slowdown"


def signal(cutoff, ip, cpi):
    common = ip.index.intersection(cpi.index)
    month = cutoff.to_period("M")
    if common.empty or not month - 3 <= common.max() < month:
        raise ValueError(f"Check latest common observation at {cutoff}")
    m = common.max()
    row = dict(cutoff=cutoff, target_month=month + 1, observed_month=m)
    for name, series in zip(IDS, (ip, cpi)):
        if not all(m-k in common for k in (0, 3, 12, 15)):
            raise ValueError(f"Incomplete lookback at {cutoff}")
        now = 100 * (series[m] / series[m-12] - 1)
        prev = 100 * (series[m-3] / series[m-15] - 1)
        row[name + "_yoy"] = now
        row[name + "_previous_yoy"] = prev
        row[name + "_change_pp"] = now - prev
    row["regime"] = classify(row["INDPRO_change_pp"], row["CPIAUCSL_change_pp"])
    return row


def build():
    ROOT.mkdir(parents=True, exist_ok=True)
    pairs = [(t, d) for d in DATES for t in IDS]
    with ThreadPoolExecutor(max_workers=4) as pool:
        frames = dict(zip(pairs, pool.map(fetch, pairs)))
    rows = [signal(d, *(frames[t, d] for t in IDS)) for d in DATES]
    out = pd.DataFrame(rows)
    # Re-evaluate the same observation months using only the last development vintage.
    # Diagnostic only. Never pass the retrospective labels to a trading rule.
    retro = []
    for row in rows:
        m = row["observed_month"]
        fixed = [frames[t, DATES[-1]].loc[:m] for t in IDS]
        alt = signal(row["cutoff"], *fixed)
        if alt["observed_month"] != m:
            raise ValueError("Observation mismatch")
        retro.append(alt["regime"])
    out.to_csv(ROOT / "regimes.csv", index=False)
    audit = out[["target_month", "regime"]].copy()
    audit["nov_2017_reconstruction"] = retro
    audit.to_csv(ROOT / "revision_check.csv", index=False)
    print(out.regime.value_counts())
    print("Reclassified months:", (out.regime != retro).sum())
    return out


if __name__ == "__main__":
    build()
