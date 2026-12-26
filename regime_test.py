"""H1: next calendar month association only, not strategy P&L."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.multitest import multipletests

from macro import DATES, ROOT
from saa import ASSETS, validate

ORDER = ["goldilocks", "overheating", "slowdown", "stagflation"]


def compare(r, labels):
    validate(r)
    expected = DATES.to_period("M") + 1
    if not labels.index.equals(expected) or set(labels) != set(ORDER) or labels.isna().any():
        raise ValueError("Check signal months and regime coverage")
    x = pd.get_dummies(labels, dtype=float)[ORDER].to_numpy()
    # No intercept: coefficients are the four conditional means.
    contrasts = np.eye(4)[1:] - np.eye(4)[0]
    rows = []
    for lag in (3, 1, 6):
        for ticker in ASSETS:
            fit = OLS(r[ticker].to_numpy(), x).fit(
                cov_type="HAC", cov_kwds={"maxlags": lag, "use_correction": True})
            v = contrasts @ fit.cov_params() @ contrasts.T
            if np.linalg.matrix_rank(v) != 3:
                raise ValueError("Singular contrast covariance")
            test = fit.wald_test(contrasts, use_f=False, scalar=True)
            rows.append([lag, ticker, *fit.params, test.statistic, test.pvalue])
    result = pd.DataFrame(rows, columns=["lag", "asset", *ORDER, "wald", "p"])
    result["holm"] = result.groupby("lag").p.transform(
        lambda p: multipletests(p, method="holm")[1])
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path, nargs="?")
    folder = parser.parse_args().folder
    if folder is None:
        paths = sorted(Path("data/local").glob("*/krw.csv"))
        if not paths:
            parser.error("Run market_data.py first")
        folder = paths[-1].parent
    r = pd.read_csv(folder / "krw.csv", index_col=0, parse_dates=True)
    data = pd.read_csv(ROOT / "regimes.csv", parse_dates=["cutoff"])
    if not pd.DatetimeIndex(data.cutoff).equals(DATES):
        raise ValueError("Incorrect decision cutoffs")
    labels = pd.Series(data.regime.values, index=pd.PeriodIndex(data.target_month, freq="M"))
    result = compare(r, labels)
    result.to_csv(folder / "h1.csv", index=False)
    print(result.round(5).to_string(index=False))


if __name__ == "__main__":
    main()
