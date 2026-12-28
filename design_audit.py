"""Data availability for v0.2 only. Never fit or rank strategies here."""
import re
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import exchange_calendars as xc
import numpy as np
import pandas as pd
from openpyxl import load_workbook

from macro import IDS, parse
from market_data import ASSETS

ROOT = Path("data/local/design")
EARLY = pd.date_range("2008-03-31", "2009-11-30", freq="ME")
LONG = pd.period_range("1999-01", "2017-07", freq="M")
PHILLY = ("https://www.philadelphiafed.org/-/media/FRBP/Assets/"
          "Surveys-And-Data/real-time-data/data-files/xlsx/")
FRENCH = ("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/"
          "Historical_Archives/08%202017%20Update/ftp/F-F_Research_Data_Factors_CSV.zip")
FX = ("https://fred.stlouisfed.org/graph/fredgraph.csv?"
      "id=DEXKOUS&cosd=2008-03-01&coed=2009-12-31")


def cached(name, url):
    path = ROOT / name
    if not path.exists():
        with urlopen(url, timeout=90) as response:
            path.write_bytes(response.read())
    return path


def vintage(pair):
    ticker, d = pair
    url = ("https://alfred.stlouisfed.org/graph/alfredgraph.csv"
           f"?id={ticker}&vintage_date={d:%Y-%m-%d}&cosd=2006-01-01&coed={d:%Y-%m-%d}")
    path = cached(f"{ticker}_{d:%Y%m%d}.csv", url)
    return parse(path.read_bytes(), ticker, d)


def check_inputs(a, b, cutoff):
    common = a.dropna().index.intersection(b.dropna().index)
    if common.empty or not cutoff-3 <= common.max() < cutoff:
        raise ValueError(f"Invalid latest common month at {cutoff}")
    m = common.max()
    for s in (a, b):
        vals = s.reindex([m, m-3, m-12, m-15]).to_numpy(dtype=float)
        if not np.isfinite(vals).all() or (vals <= 0).any():
            raise ValueError(f"Missing lookback at {cutoff}")
    return m


def check_prices(prices, fx):
    dates = xc.get_calendar("XNYS", start="2008-03-31", end="2009-12-31").sessions
    p = prices.loc["2008-03-31":, ASSETS]
    if not p.index.equals(dates) or not np.isfinite(p.values).all() or (p <= 0).any().any():
        raise ValueError("Incomplete ETF history")
    monthly = p.groupby(p.index.to_period("M")).tail(1)
    if not monthly.index.to_period("M").equals(EARLY.to_period("M").append(
            pd.PeriodIndex(["2009-12"], freq="M"))):
        raise ValueError("Missing month-end")
    fx = fx.dropna()
    if not fx.index.is_unique or not fx.index.is_monotonic_increasing:
        raise ValueError("Invalid FX dates")
    matched = fx.reindex(monthly.index, method="ffill", tolerance=pd.Timedelta(days=4))
    if not np.isfinite(matched).all() or (matched <= 0).any():
        raise ValueError("Missing FX")
    return len(p), len(monthly), len(monthly.index.difference(fx.index))


def philly(ticker):
    path = cached(ticker+".xlsx", PHILLY+ticker+"MvMd.xlsx")
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb.active
        vintages = LONG - 1
        header = next(ws.values)
        cols = [header.index(f"{ticker.upper()}{v.year%100:02}M{v.month}") for v in vintages]
        # Select only development vintages and dates before reading numeric values.
        rows = {}
        for row in ws.iter_rows(min_row=2, max_col=max(cols)+1, values_only=True):
            m = pd.Period(str(row[0]).replace(":", "-"), freq="M")
            if m > vintages.max():
                break
            if m >= vintages.min()-18:
                if m in rows:
                    raise ValueError("Duplicate month")
                rows[m] = [row[k] if m < v else None for k, v in zip(cols, vintages)]
        panel = pd.DataFrame.from_dict(rows, orient="index", columns=vintages)
        return panel.replace("#N/A", np.nan).astype(float)
    finally:
        wb.close()


def check_market():
    with ZipFile(cached("ff.zip", FRENCH)) as z:
        text = z.read(z.namelist()[0]).decode("latin1")
    if "201707" not in text[:200] or "Mkt-RF" not in text:
        raise ValueError("Check French archive vintage")
    values = {}
    for line in text.splitlines():
        if re.match(r"^\d{6},", line):
            date, value, *_ = line.split(",")
            m = pd.Period(date, freq="M")
            if m in LONG:
                if m in values or not np.isfinite(float(value)) or float(value) <= -99:
                    raise ValueError("Invalid market row")
                values[m] = float(value)
    if set(values) != set(LONG):
        raise ValueError("Missing market months")
    return values


def early_market():
    ROOT.mkdir(parents=True, exist_ok=True)
    path = ROOT / "etf.csv"
    if not path.exists():
        import yfinance as yf
        p = yf.download(ASSETS, start="2008-03-01", end="2010-01-01",
                        auto_adjust=False, threads=False, progress=False, ignore_tz=True)
        p["Adj Close"].to_csv(path)
    prices = pd.read_csv(path, index_col=0, parse_dates=True)
    fx = pd.read_csv(cached("fx.csv", FX), index_col=0, parse_dates=True, na_values=["."])
    return prices, fx.DEXKOUS


def main():
    prices, spot = early_market()
    print("Trading days, marks, FX carry:", check_prices(prices, spot))
    check_market()
    ip, cpi = philly("ipt"), philly("pcpi")
    long_obs = [check_inputs(ip[v], cpi[v], v) for v in LONG-1]
    print("US proxy months:", len(long_obs))
    pairs = [(t, d) for d in EARLY for t in IDS]
    with ThreadPoolExecutor(4) as pool:
        frames = dict(zip(pairs, pool.map(vintage, pairs)))
    obs = [check_inputs(*(frames[t, d] for t in IDS), d.to_period("M")) for d in EARLY]
    print("Additional ETF months:", len(obs))
    for name, months, observations in [("etf", EARLY.to_period("M")+1, obs),
                                        ("us", LONG, long_obs)]:
        pd.DataFrame({"target": months, "cutoff": months-1, "observed": observations}
                     ).to_csv(ROOT / (name+"_coverage.csv"), index=False)
    files = [p for p in ROOT.iterdir() if p.suffix in (".csv", ".xlsx", ".zip")]
    (ROOT / "sha256.txt").write_text("".join(
        f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(files)))


if __name__ == "__main__":
    main()
