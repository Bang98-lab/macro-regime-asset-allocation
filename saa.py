"""Development-only KRW capital market estimates and SAA diagnostics."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from market_data import ASSETS, MONTHS

POLICY = np.array([.45, .25, .15, .10, .05])


def validate(r):
    if not r.index.to_period("M").equals(MONTHS[1:]):
        raise ValueError("Expected exactly Jan 2010 to Dec 2017 in order")
    if list(r.columns) != ASSETS or not np.isfinite(r.values).all() or (r <= -1).any().any():
        raise ValueError("Check columns and monthly decimal returns")


def optimize(mu, cov, floor=None, band=1.):
    """Long-only minimum variance, optional annual arithmetic return floor."""
    lo = np.maximum(0., POLICY - band)
    hi = np.minimum(1., POLICY + band)
    constraints = [dict(type="eq", fun=lambda w: w.sum() - 1)]
    if floor is not None:
        constraints.append(dict(type="ineq", fun=lambda w: w @ mu - floor))
    fit = minimize(lambda w: w @ cov @ w, POLICY, jac=lambda w: 2 * cov @ w,
                   method="SLSQP", bounds=list(zip(lo, hi)), constraints=constraints,
                   options={"ftol": 1e-13, "maxiter": 500})
    w = fit.x
    if (not fit.success or not np.isfinite(w).all() or abs(w.sum()-1) > 1e-8
            or (w < lo-1e-8).any() or (w > hi+1e-8).any()
            or (floor is not None and w @ mu < floor-1e-8)):
        raise ValueError(f"Optimization failed: {fit.message}")
    return w


def analyze(r):
    validate(r)
    rows = []
    for name, sample in [("full", r), ("2010-13", r.iloc[:48]), ("2014-17", r.iloc[48:])]:
        mu = sample.mean().to_numpy() * 12
        cov = sample.cov().to_numpy() * 12
        gmv = optimize(mu, cov)
        portfolios = {"policy": POLICY, "60-40": np.array([.6, .4, 0, 0, 0]),
                      "min_variance": gmv, "band_5pp": optimize(mu, cov, band=.05)}
        if name == "full":
            targets = np.linspace(gmv @ mu, mu.max(), 11)
            for i, floor in enumerate(targets):
                portfolios[f"frontier_{i}"] = optimize(mu, cov, floor=floor)
        for model, w in portfolios.items():
            vol = np.sqrt(w @ cov @ w)
            np.testing.assert_allclose(vol, (sample @ w).std() * np.sqrt(12), atol=1e-12)
            rows.append([name, model, *w, w @ mu, vol])
    return pd.DataFrame(rows, columns=["period", "model", *ASSETS, "mean", "vol"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path, nargs="?")
    folder = parser.parse_args().folder
    if folder is None:
        paths = sorted(Path("data/local").glob("*/krw.csv"))
        if not paths:
            parser.error("Run python market_data.py first")
        folder = paths[-1].parent
    r = pd.read_csv(folder / "krw.csv", index_col=0, parse_dates=True)
    report = analyze(r)
    report.to_csv(folder / "saa.csv", index=False)
    print(folder)
    print(report.round(5).to_string(index=False))
    print("Annual arithmetic means", (12*r.mean()).round(6))


if __name__ == "__main__":
    main()
