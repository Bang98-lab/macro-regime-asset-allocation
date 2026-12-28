"""KRW safe-haven research. Development sample only, returns in decimals."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import design_audit
import market_data
from market_data import ASSETS
from saa import POLICY

MONTHS = pd.period_range("2008-04", "2017-12", freq="M")
RATIOS = (0., .25, .50, .75, 1.)
CARRY = (-.02, 0., .02)


def inputs(folder):
    def read(path):
        return pd.read_csv(path, index_col=0, parse_dates=True, na_values=["."])

    prices = read(folder / "prices.csv")
    fx = read(folder / "fx.csv").DEXKOUS
    market_data.verify_sessions(prices)
    later = market_data.calculate(prices, fx)
    early, spot = design_audit.early_market()
    early = early[ASSETS]
    design_audit.check_prices(early, spot)
    marks = early.loc["2008-03-31":].groupby(lambda d: d.to_period("M")).tail(1)
    rates = spot.dropna().reindex(marks.index, method="ffill", tolerance=pd.Timedelta(days=4))

    def join(a, b):
        # Each file supplies its own December 2009 base or ending value.
        result = pd.concat([a.pct_change(fill_method=None).iloc[1:], b])
        result.index = result.index.to_period("M")
        if not result.index.equals(MONTHS) or not np.isfinite(result).all().all():
            raise ValueError("Expected complete development months")
        return result

    usd = join(marks, later["usd"])
    f = join(rates, later["marks"].krw_per_usd.pct_change(fill_method=None).iloc[1:])
    direct = join(marks.mul(rates, axis=0), later["krw"])
    np.testing.assert_allclose(translate(usd, f), direct, atol=1e-12, rtol=0)
    return usd, f


def translate(usd, f):
    if not usd.index.equals(f.index):
        raise ValueError("Mismatched months")
    return (1 + usd).mul(1 + f, axis=0) - 1


def stress_mask(stock, pct=10):
    if not 0 < pct < 100 or not np.isfinite(stock).all():
        raise ValueError("Invalid stress definition")
    n = int(np.ceil(len(stock)*pct/100))
    return stock.rank(method="first") <= n


def describe(usd, f, pct=10, currency="USD"):
    krw = translate(usd, f)
    s = stress_mask((usd if currency == "USD" else krw).ACWI, pct)
    parts = pd.DataFrame({"bond": usd.IEF, "fx": f, "interaction": usd.IEF*f,
                          "total": krw.IEF, "gap": f-usd.IEF,
                          "excess": krw.IEF-krw.BIL})
    tail = krw.loc[s]
    summary = pd.DataFrame({
        "corr_other": krw.loc[~s].corr().ACWI,
        "tail_mean": tail.mean(), "loss_count": (tail < 0).sum(),
        "joint_loss_count": (tail.loc[tail.ACWI < 0] < 0).sum(),
        "excess_over_BIL": tail.mean()-tail.BIL.mean()})
    return parts.loc[s], summary


def intervals(usd, f, block=3, reps=10000):
    """Resample whole months, re-rank USD equities and compute both contrasts."""
    n = len(f)
    if not 1 <= block <= n:
        raise ValueError("Invalid block length")
    rng = np.random.default_rng(20261228)
    starts = rng.integers(n, size=(reps, (n+block-1)//block))
    idx = ((starts[:, :, None] + np.arange(block)) % n).reshape(reps, -1)[:, :n]
    ranks = np.argsort(usd.ACWI.to_numpy()[idx], axis=1, kind="stable")
    selected = np.take_along_axis(idx, ranks[:, :(n+9)//10], axis=1)
    contrasts = np.column_stack([f-usd.IEF, (usd.IEF-usd.BIL)*(1+f)])
    draws = contrasts[selected].mean(axis=1)
    return pd.DataFrame(np.quantile(draws, [.0125, .9875], axis=0).T,
                        index=["gap", "excess"], columns=["low", "high"])


def hedge(krw, f, ratio, annual_net):
    """Short USD at fixed opening notional. Net premium is a scenario."""
    if not 0 <= ratio <= 1 or not krw.index.equals(f.index):
        raise ValueError("Invalid notional or dates")
    return krw + ratio*(annual_net/12 - f)


def risk(r):
    if len(r) < 2 or not np.isfinite(r).all() or (r <= -1).any():
        raise ValueError("Invalid monthly returns")
    nav = np.r_[1., (1+r).cumprod()]
    worst = np.sort(r)
    whole, remainder = divmod(len(r), 10)
    es = -(worst[:whole].sum() + remainder/10*worst[whole])/(len(r)/10)
    return dict(es90=es, cagr=nav[-1]**(12/len(r))-1, vol=r.std(ddof=1)*np.sqrt(12),
                mdd=(nav/np.maximum.accumulate(nav)-1).min())


def scenarios(krw, f):
    panel = krw[ASSETS].assign(fund=krw[ASSETS] @ POLICY)
    rows = []
    for name, series in panel.items():
        for h in RATIOS:
            for k in CARRY:
                rows.append(dict(asset=name, h=h, carry=k, **risk(hedge(series, f, h, k))))
    return pd.DataFrame(rows)


def screen(grid, tolerance=.005):
    fund = grid[grid.asset == "fund"].copy()
    if (len(fund) != len(CARRY)*len(RATIOS) or set(fund.carry) != set(CARRY)
            or set(fund.h) != set(RATIOS) or fund.duplicated(["h", "carry"]).any()
            or not np.isfinite(fund[["cagr", "es90"]]).all().all() or tolerance < 0):
        raise ValueError("Incomplete scenario grid or invalid limit")
    base = fund.loc[fund.h == 0].set_index("carry").cagr
    fund["gap"] = fund.cagr - fund.carry.map(base)
    stats = fund.groupby("h").agg(worst_es=("es90", "max"), min_gap=("gap", "min"))
    stats["eligible"] = stats.min_gap >= -tolerance
    return stats, stats.loc[stats.eligible, "worst_es"].idxmin()


def run(folder):
    usd, f = inputs(folder)
    krw = translate(usd, f)
    tail, summary = describe(usd, f)
    output = folder / "krw_study"
    output.mkdir(exist_ok=True)
    tail.to_csv(output / "attribution.csv")
    summary.to_csv(output / "diversification.csv")
    ci = pd.concat({b: intervals(usd, f, b) for b in (1, 3, 6)}, names=["block", "test"])
    ci.to_csv(output / "intervals.csv")
    checks = []
    for pct, currency, start in [(10, "USD", 0), (5, "USD", 0), (15, "USD", 0),
                                 (10, "KRW", 0), (10, "USD", 21)]:
        rows, _ = describe(usd.iloc[start:], f.iloc[start:], pct, currency)
        checks.append(dict(start=usd.index[start], pct=pct, currency=currency,
                           months=len(rows), overlap=len(rows.index.intersection(tail.index)),
                           **rows.mean().to_dict()))
    checks = pd.DataFrame(checks)
    checks.to_csv(output / "sensitivity.csv", index=False)
    grid = scenarios(krw, f)
    grid.to_csv(output / "hedges.csv", index=False)
    for table in (checks, ci, summary, grid.loc[grid.asset == "fund"]):
        print(table.round(6).to_string())
    for limit in (0., .005, .01):
        stats, h = screen(grid, limit)
        if limit == .005:
            stats.to_csv(output / "screen.csv")
            print(stats.round(6).to_string())
        print("CAGR limit", limit, "candidate", h)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path, nargs="?")
    folder = parser.parse_args().folder
    if folder is None:
        files = sorted(Path("data/local").glob("*/prices.csv"))
        if not files:
            parser.error("Run market_data.py first")
        folder = files[-1].parent
    run(folder)
