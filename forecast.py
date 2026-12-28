"""Development-only H2 forecasts under the v0.2 protocol. Decimal targets."""
from pathlib import Path
import argparse

import numpy as np
import pandas as pd
from statsmodels.regression.linear_model import OLS

import design_audit as audit
import macro
from market_data import ASSETS
from saa import validate

CHANGE = [t + "_change_pp" for t in macro.IDS]
LEVEL = [t + "_yoy" for t in macro.IDS]
ETF = pd.period_range("2008-04", "2017-12", freq="M")
MODELS = ["M0", "M1", "M2", "M3"]


def assemble(rows, y, months):
    frame = pd.DataFrame(rows).set_index("target_month")
    if (not frame.index.equals(months) or not y.index.equals(months)
            or not pd.DatetimeIndex(frame.cutoff).equals((months-1).to_timestamp("M"))
            or (pd.PeriodIndex(frame.observed_month, freq="M") >= months-1).any()):
        raise ValueError("Check signal cutoff and return month alignment")
    frame["y"] = y
    if not np.isfinite(frame[CHANGE + LEVEL + ["y"]]).all().all():
        raise ValueError("Missing or nonfinite input")
    return frame


def etf_data(folder):
    r = pd.read_csv(folder / "krw.csv", index_col=0, parse_dates=True)
    validate(r)
    r.index = r.index.to_period("M")
    p = pd.read_csv(audit.ROOT / "etf.csv", index_col=0, parse_dates=True)
    fx = pd.read_csv(audit.ROOT / "fx.csv", index_col=0, parse_dates=True,
                     na_values=["."]).DEXKOUS
    audit.check_prices(p, fx)
    marks = p[ASSETS].groupby(p.index.to_period("M")).tail(1)
    applied = fx.dropna().reindex(marks.index, method="ffill", tolerance=pd.Timedelta(days=4))
    early = marks.mul(applied, axis=0).pct_change(fill_method=None).iloc[1:]
    early.index = early.index.to_period("M")
    # Join monthly returns only. No ratio across adjusted-price downloads.
    both = pd.concat([early, r])
    rows = [macro.signal(d, *(loader((t, d)) for t in macro.IDS))
            for dates, loader in [(audit.EARLY, audit.vintage), (macro.DATES, macro.fetch)]
            for d in dates]
    return assemble(rows, both.ACWI - both.AGG, ETF)


def us_data():
    ip, cpi = audit.philly("ipt"), audit.philly("pcpi")
    rows = [macro.signal(v.to_timestamp("M"), ip[v].dropna(), cpi[v].dropna())
            for v in audit.LONG - 1]
    y = pd.Series(audit.check_market(), dtype=float).sort_index() / 100
    return assemble(rows, y, audit.LONG)


def design(df, features):
    return np.column_stack([np.ones(len(df)), df[features].to_numpy()])


def walk(df, warmup):
    if (not 3 <= warmup < len(df) or df.index[-1] > pd.Period("2017-12")
            or not df.index.equals(pd.period_range(df.index[0], df.index[-1], freq="M"))):
        raise ValueError("Check training window")
    if df.regime.isna().any() or not np.isfinite(df[CHANGE + LEVEL + ["y"]]).all().all():
        raise ValueError("Missing or nonfinite input")
    y = df.y.to_numpy()
    g = df.regime.to_numpy()
    x1, x3 = design(df, CHANGE), design(df, LEVEL)
    records = []
    for i in range(warmup, len(df)):
        history = y[:i]
        estimates = []
        for x in (x1, x3):
            coef, _, rank, _ = np.linalg.lstsq(x[:i], history, rcond=None)
            if rank != x.shape[1]:
                raise ValueError("Rank-deficient training design")
            estimates.append(x[i] @ coef)
        subset = history[g[:i] == g[i]]
        m0 = history.mean()
        m2 = subset.mean() if len(subset) else m0
        records.append([y[i], m0, estimates[0], m2, estimates[1], len(subset) == 0])
    return pd.DataFrame(records, index=df.index[warmup:], columns=["y", *MODELS, "fallback"])


def score(out):
    errors = out[MODELS].sub(out.y, axis=0)
    mse = errors.pow(2).mean()
    if out.empty or mse.M0 <= 0 or not np.isfinite(errors.to_numpy()).all():
        raise ValueError("Invalid forecast or zero baseline error")
    return pd.DataFrame({"RMSE_pp": 100*np.sqrt(mse), "MAE_pp": 100*errors.abs().mean(),
                         "R2_OS": 1 - mse/mse.M0})


def influence(out):
    """Post hoc, fixed forecasts. Drop one loss pair at a time, never refit."""
    base = ((out.y - out.M0)*100)**2
    model = ((out.y - out.M1)*100)**2
    remaining = base.sum() - base
    return pd.DataFrame({"gain_pp2": base - model,
                         "R2_OS_without_month": 1 - (model.sum() - model)/remaining.where(remaining > 0)})


def diagnostics(df):
    fit = OLS(df.y.to_numpy(), design(df, CHANGE)).fit(
        cov_type="HAC", cov_kwds={"maxlags": 3, "use_correction": True})
    test = fit.wald_test(np.eye(3)[1:], use_f=False, scalar=True)
    return dict(zip(["intercept", "growth", "inflation"], fit.params),
                joint_p=test.pvalue, in_sample_r2=fit.rsquared)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path, nargs="?")
    folder = parser.parse_args().folder
    if folder is None:
        paths = sorted(Path("data/local").glob("*/krw.csv"))
        if not paths:
            parser.error("Run market_data.py first")
        folder = paths[-1].parent
    etf = etf_data(folder)
    scores, checks = {}, {}
    for label, df, start in [("ETF", etf, 60), ("ETF_2010", etf.iloc[21:], 39),
                             ("US", us_data(), 60)]:
        out = walk(df, start)
        scores[label] = score(out)
        checks[label] = dict(n=len(df), forecasts=len(out), fallback=out.fallback.sum(),
                             **diagnostics(df))
        if label == "ETF":
            impact = influence(out)
            impact.to_csv(folder / "h2_influence.csv")
            print("M1 lower absolute error:", (impact.gain_pp2 > 0).sum(),
                  "nonpositive after omission:", (impact.R2_OS_without_month <= 0).sum())
        df.to_csv(folder / f"h2_{label}_input.csv")
        out.to_csv(folder / f"h2_{label}_predictions.csv")
    checks = pd.DataFrame.from_dict(checks, orient="index")
    checks.to_csv(folder / "h2_diagnostics.csv", index_label="sample")
    print(checks.to_string())
    report = pd.concat(scores, names=["sample", "model"])
    report.to_csv(folder / "h2_scores.csv")
    print(report.to_string())
    print("ETF M1:", "review rules" if scores["ETF"].loc["M1", "R2_OS"] > 0 else "stop")


if __name__ == "__main__":
    main()
