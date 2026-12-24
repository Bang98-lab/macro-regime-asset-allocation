"""Development sample only. Run from the repository root with Python 3.12."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ASSETS = ["ACWI", "AGG", "IEF", "GLD", "BIL"]
START, END = "2009-12-01", "2018-01-01"  # exclusive end
MONTHS = pd.period_range("2009-12", "2017-12", freq="M")
FX_URL = ("https://fred.stlouisfed.org/graph/fredgraph.csv?"
          "id=DEXKOUS&cosd=2009-12-01&coed=2017-12-31")


def download():
    import yfinance as yf

    daily = yf.download(ASSETS, start=START, end=END, interval="1d",
                        auto_adjust=False, threads=False, progress=False,
                        ignore_tz=True, group_by="column")
    if daily.empty or "Adj Close" not in daily:
        raise RuntimeError("Yahoo Finance에서 수정종가를 받지 못했습니다.")
    prices = daily["Adj Close"].loc[:, ASSETS]
    fx = pd.read_csv(FX_URL, index_col=0, parse_dates=[0], na_values=["."])
    return prices, fx["DEXKOUS"]


def clean(data):
    if not isinstance(data.index, pd.DatetimeIndex) or data.index.hasnans:
        raise ValueError("Invalid date")
    if not data.index.is_unique or not data.index.is_monotonic_increasing:
        raise ValueError("Duplicate or unsorted dates")
    if (data.index < START).any() or (data.index >= END).any():
        raise ValueError("Outside development window")
    observed = data.to_numpy(dtype=float)
    if np.isinf(observed).any() or (observed <= 0).any():
        raise ValueError("Nonpositive or infinite quote")


def calculate(prices, fx):
    prices = prices.loc[:, ASSETS].astype(float)
    fx = fx.astype(float)
    clean(prices)
    clean(fx)
    # Keep entire rows together. Never mix ETF quotes from different dates.
    period = prices.index.to_period("M")
    ends = prices.groupby(period).tail(1)
    months = ends.index.to_period("M")
    if not months.equals(MONTHS) or ends.isna().any().any():
        raise ValueError("Missing month or month-end ETF quote")
    if ((months.to_timestamp("M") - ends.index).days > 4).any():
        raise ValueError("Check truncated month-end data")
    valid_fx = fx.dropna().rename("krw_per_usd").rename_axis("fx_date")
    marks = pd.merge_asof(ends.rename_axis("date").reset_index(),
                          valid_fx.reset_index(), left_on="date", right_on="fx_date",
                          direction="backward", tolerance=pd.Timedelta(days=4)).set_index("date")
    if marks["fx_date"].isna().any():
        raise ValueError("Missing FX within four calendar days")
    usd = ends.pct_change(fill_method=None).iloc[1:]
    fx_return = marks.krw_per_usd.pct_change(fill_method=None).iloc[1:]
    krw = (1 + usd).mul(1 + fx_return, axis=0) - 1
    direct = ends.mul(marks.krw_per_usd, axis=0).pct_change(fill_method=None).iloc[1:]
    np.testing.assert_allclose(krw, direct, atol=1e-12, rtol=0)
    summary = pd.DataFrame({
        "months": krw.count(),
        "usd_fx_correlation": usd.assign(fx=fx_return).corr().loc[ASSETS, "fx"],
        "usd_volatility": usd.std(ddof=1) * np.sqrt(12),
        "monthly_mean": krw.mean(),
        "cagr": (1 + krw).prod() ** (12 / len(krw)) - 1,
        "annualized_volatility": krw.std(ddof=1) * np.sqrt(12),
    })
    return {"marks": marks, "usd": usd, "krw": krw, "summary": summary,
            "correlation": krw.corr(), "annual_covariance": krw.cov() * 12}


def verify_sessions(prices):
    import exchange_calendars as xc

    sessions = xc.get_calendar("XNYS", start=START, end="2017-12-31").sessions
    if not sessions.equals(prices.index) or prices.isna().any().any():
        raise ValueError("Check daily ETF quotes against XNYS calendar")


def main():
    prices, fx = download()
    verify_sessions(prices)
    results = calculate(prices, fx)
    now = datetime.now(timezone.utc)
    folder = Path("data/local") / now.strftime("%Y%m%dT%H%M%SZ")
    folder.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for name, frame in {"prices": prices, "fx": fx, **results}.items():
        path = folder / (name + ".csv")
        frame.to_csv(path)
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    marks = results["marks"]
    audit = dict(retrieved_utc=now.isoformat(), fx_url=FX_URL, assets=ASSETS,
                 prices_source="Yahoo Finance Adj Close via yfinance",
                 missing_daily_prices=prices.isna().sum().to_dict(),
                 fx_carry_days=(marks.index - marks.fx_date).dt.days.tolist(),
                 files_sha256=hashes)
    (folder / "audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(results["summary"].round(5))
    print("Saved:", folder)


if __name__ == "__main__":
    main()
