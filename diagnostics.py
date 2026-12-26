"""Exploratory H1 diagnostics. Inputs are decimal returns, outputs in percentage points."""
from itertools import combinations
from pathlib import Path
import argparse

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import chi2, ncx2, norm
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.multitest import multipletests

from regime_test import ORDER, ASSETS, DATES, ROOT, validate

C = np.eye(4)[1:] - np.eye(4)[0]


def sensitivity(v, alpha):
    # Alternative: one regime is 1 percentage point above the other three.
    critical = chi2.isf(alpha, 3)
    required = brentq(lambda k: ncx2.sf(critical, 3, k) - .8, 0, 100)
    for i, name in enumerate(ORDER):
        d = C[:, i]
        k = d @ np.linalg.solve(v, d)
        yield name, ncx2.sf(critical, 3, k), np.sqrt(required / k)


def risk_tests(r, x, pairs):
    """HAC delta method for group variances and Pearson correlations."""
    y = r.to_numpy()
    mean = x @ ((x.T @ y) / x.sum(axis=0)[:, None])
    u = y - mean
    variance = x @ ((x.T @ (u**2)) / x.sum(axis=0)[:, None])
    if (variance <= 0).any():
        raise ValueError("Zero within-regime variance")
    z = u / np.sqrt(variance)
    rows = []

    def test(family, asset, pseudo):
        fit = OLS(pseudo, x).fit(cov_type="HAC",
                                 cov_kwds={"maxlags": 3, "use_correction": True})
        if np.linalg.matrix_rank(C @ fit.cov_params() @ C.T) != 3:
            raise ValueError("Degenerate risk test")
        p = fit.wald_test(C, use_f=False, scalar=True).pvalue
        rows.append([family, asset, *fit.params, p])

    for i, name in enumerate(ASSETS):
        test("variance", name, u[:, i]**2)
    for a, b in pairs:
        i, j = ASSETS.index(a), ASSETS.index(b)
        product = z[:, i] * z[:, j]
        rho = x @ ((x.T @ product) / x.sum(axis=0))
        influence = product - rho * (z[:, i]**2 + z[:, j]**2) / 2
        test("correlation", a+"-"+b, rho + influence)
    result = pd.DataFrame(rows, columns=["family", "asset", *ORDER, "p"])
    result["holm"] = multipletests(result.p, method="holm")[1]
    return result


def block_check(r, x, length, draws=5000):
    """Circular blocks of joint (regime, returns) rows. Centered max contrast."""
    n = len(x)
    rng = np.random.default_rng(20261226 + length)
    starts = rng.integers(n, size=(draws, (n + length - 1)//length))
    idx = (starts[:, :, None] + np.arange(length)).reshape(draws, -1)[:, :n] % n
    idx = np.vstack([np.arange(n), idx])
    idx = idx[(x[idx].sum(axis=1) >= 4).all(axis=1)]
    if len(idx) < draws * .9:
        raise ValueError("Insufficient draws with four observations per group")
    y = r.to_numpy()[idx]
    stats = []
    i, j = np.triu_indices(5, 1)
    for group in x.T:
        mask = group[idx, None]
        count = mask.sum(axis=1, keepdims=True)
        u = (y - (y * mask).sum(axis=1, keepdims=True) / count) * mask
        cov = (u.transpose(0, 2, 1) @ u) / count
        var = np.diagonal(cov, axis1=1, axis2=2)
        corr = cov[:, i, j] / np.sqrt(var[:, i] * var[:, j])
        stats.append(np.column_stack([var, corr]))
    a = np.stack(stats, axis=1)
    if not np.isfinite(a).all():
        raise ValueError("Invalid resample")
    observed = np.ptp(a[0], axis=0)
    simulated = np.ptp(a[1:] - a[0], axis=1)
    p = (1 + (simulated >= observed).sum(axis=0)) / len(a)
    return pd.DataFrame({"block": length, "draws": len(a)-1,
                         "asset": ASSETS + [a+"-"+b for a,b in combinations(ASSETS, 2)],
                         "p": p, "holm": multipletests(p, method="holm")[1]})


def analyze(krw, usd, data):
    for frame in (krw, usd):
        validate(frame)
    if (not krw.index.equals(usd.index)
            or not pd.DatetimeIndex(data.cutoff).equals(DATES)
            or not pd.PeriodIndex(data.target_month, freq="M").equals(DATES.to_period("M")+1)
            or data.regime.isna().any() or set(data.regime) != set(ORDER)):
        raise ValueError("Invalid dates or regimes")
    x = pd.get_dummies(data.regime, dtype=float)[ORDER].to_numpy()
    groups = krw.groupby(data.regime.to_numpy())
    pairs = list(combinations(ASSETS, 2))
    spread = pd.DataFrame({a+"-"+b: krw[a]-krw[b] for a, b in pairs})
    tests, intervals, power, means = [], [], [], []
    for family, frame in [("KRW", krw), ("USD", usd), ("spread", spread)]:
        for asset in frame:
            y = frame[asset].to_numpy()*100
            fit = OLS(y, x).fit(cov_type="HAC",
                                cov_kwds={"maxlags": 3, "use_correction": True})
            v = C @ fit.cov_params() @ C.T
            if np.linalg.matrix_rank(v) != 3 or np.var(y) == 0:
                raise ValueError("Degenerate regression")
            eta = np.var(fit.fittedvalues) / np.var(y)
            tests.append([family, asset, eta, fit.wald_test(C, use_f=False, scalar=True).pvalue])
            means.append([family, asset, *fit.params])
            if family != "KRW":
                continue
            for alpha in (.05, .01):
                for row in sensitivity(v, alpha):
                    power.append([asset, alpha, *row])
            for i, j in combinations(range(4), 2):
                d = np.eye(4)[i] - np.eye(4)[j]
                diff = d @ fit.params
                se = np.sqrt(d @ fit.cov_params() @ d)
                z = norm.isf(.025)
                intervals.append([asset, ORDER[i], ORDER[j], diff, diff-z*se, diff+z*se])
    tests = pd.DataFrame(tests, columns=["family", "asset", "eta2", "p"])
    tests["holm"] = tests.groupby("family").p.transform(
        lambda p: multipletests(p, method="holm")[1])
    return {
        "tests": tests,
        "risk_tests": risk_tests(krw, x, pairs),
        "means_pct": pd.DataFrame(means, columns=["family", "asset", *ORDER]),
        "contrasts_pp": pd.DataFrame(intervals, columns=["asset", "a", "b", "a-b", "lo", "hi"]),
        "power": pd.DataFrame(power, columns=["asset", "alpha", "higher", "power_1pp", "mde_pp"]),
        "monthly_vol_pct": (100*groups.std()).loc[ORDER].rename_axis("regime").reset_index(),
        "correlations": groups.corr().rename_axis(["regime", "asset"]).reset_index(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path, nargs="?")
    folder = parser.parse_args().folder
    if folder is None:
        paths = sorted(Path("data/local").glob("*/krw.csv"))
        if not paths:
            parser.error("Run market_data.py first")
        folder = paths[-1].parent
    r = [pd.read_csv(folder / f"{t}.csv", index_col=0, parse_dates=True) for t in ("krw", "usd")]
    data = pd.read_csv(ROOT / "regimes.csv", parse_dates=["cutoff"])
    result = analyze(*r, data)
    x = pd.get_dummies(data.regime, dtype=float)[ORDER].to_numpy()
    result["block"] = pd.concat([block_check(r[0], x, k) for k in (3, 6)])
    for key, table in result.items():
        table.to_csv(folder / f"diagnostic_{key}.csv", index=False)
    print(result["tests"].round(5).to_string(index=False))


if __name__ == "__main__":
    main()
