"""Step 5 mapping from validated session levels to pre-specified estimands.

The standalone command validates configuration and uses synthetic levels only.
"""
import hashlib
import json
import math

import numpy as np
import pandas as pd

import pension_rebalance as trading
from pension_protocol import (ROOT, SPEC, POLICY, PRIMARY, paired_effects,
                              stress_mask, threshold, expected_shortfall)


def check_protocol():
    """Reject drift between the published audit, policy code and trial design."""
    folder = ROOT / "docs" / "pension"
    lock = json.loads((folder / "05_freeze.json").read_text(encoding="utf-8"))
    if lock["version"] != SPEC["version"] or not lock["sha256_lf"]:
        raise ValueError("Unexpected plan version or empty manifest")
    for name, digest in lock["sha256_lf"].items():
        content = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError("File differs from analysis plan: " + name)
    audit = json.loads((folder / "04_3_checks.json").read_text(encoding="utf-8"))
    pairs = json.loads((folder / "04_2_inputs.json").read_text(encoding="utf-8"))
    dev, future = SPEC["development"], SPEC["holdout"]
    checks = {
        "source": audit["source_manifest"] == pairs["source_manifest"],
        "real_source": (audit["source_manifest"]["synthetic_etf"] is False
                        and audit["source_manifest"]["source"] == "download"),
        "snapshot": audit["files"]["sessions.csv"]["sha256"] == dev["session_file_sha256"],
        "dates": dev["start"] == audit["start"] and audit["end"] == dev["end"] == future["anchor"],
        "pair counts": all(pairs["files"][freq + "_pairs.csv"]["rows"] ==
                           dev[freq + "_pairs_after_fx_filter"] for freq in ("weekly", "monthly")),
        "assets": trading.ASSETS == ("ACWI", "AGG", "IEF", "GLD", "BIL"),
        "weights": trading.TARGET == (.6, .1, .15, .1, .05),
        "policies": trading.POLICIES == ("hold", "quarter", "band", "partial", "asymmetric"),
        "timing": POLICY["lag_sessions"] == 1,
        "costs": POLICY["base_cost_bp"] in POLICY["cost_grid_bp"],
        "primary": (PRIMARY["id"], PRIMARY["week_ending"], PRIMARY["stress_series"]) ==
                   ("RQ2", "W-FRI", "ACWI_USD"),
        "weeks": len(pd.date_range(future["anchor"], future["last_week_ending"],
                                   freq="W-FRI")) - 1 == future["scheduled_weeks"],
        "months": len(pd.period_range(future["anchor"], future["last_month"],
                                      freq="M")) - 1 == future["scheduled_months"],
    }
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        raise ValueError("Inconsistent design: " + ", ".join(failed))


def scheduled_pairs(sessions, frequency):
    """Use the full USD grid before exclusion. Caller verifies XNYS completeness."""
    if frequency not in ("W-FRI", "M"):
        raise ValueError("Unexpected frequency")
    dates = pd.DatetimeIndex(sessions.date)
    if dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing:
        raise ValueError("Invalid date ordering")
    grid = dates.to_period(frequency)
    if len(dates) < 2 or not grid.unique().equals(pd.period_range(grid[0], grid[-1], freq=frequency)):
        raise ValueError("Missing calendar period")
    columns = [*trading.ASSETS, "krw_per_usd"]
    all_values = sessions[columns].to_numpy(dtype=float)
    if (not np.isfinite(all_values[:, :-1]).all() or np.isinf(all_values).any()
            or (all_values <= 0).any()
            or not np.array_equal(sessions.has_fx, np.isfinite(all_values[:, -1]))):
        raise ValueError("Invalid session values")
    idx = np.flatnonzero(~grid.duplicated(keep="last"))
    if frequency == "W-FRI" and grid[-1].end_time.normalize() > dates[-1]:
        idx = idx[:-1]  # omit the final incomplete week, e.g. Dec 2025
    if len(idx) < 2:
        raise ValueError("Insufficient endpoints")
    level = all_values[idx]
    returns = level[1:] / level[:-1] - 1
    frame = pd.DataFrame(returns, columns=columns)
    frame.insert(0, "start_date", dates[idx[:-1]])
    frame.insert(1, "end_date", dates[idx[1:]])
    frame["valid_fx"] = np.isfinite(returns[:, -1])
    return frame


def freeze_cutoff(weekly):
    """Calibrate only from complete scheduled development ACWI weeks."""
    d = SPEC["development"]
    dates = pd.DatetimeIndex(weekly.end_date)
    begins = pd.DatetimeIndex(weekly.start_date)
    required = pd.period_range(d["start"], d["end"], freq="W-FRI")
    if (len(weekly) != d["weekly_pairs_before_fx_filter"]
            or not dates.to_period("W-FRI").equals(required[1:])
            or not begins.to_period("W-FRI").equals(required[:-1])
            or begins[0] < pd.Timestamp(d["start"]) or dates[-1] != pd.Timestamp(d["end"])
            or not begins[1:].equals(dates[:-1]) or not (dates > begins).all()):
        raise ValueError("Expected the development weekly grid before filtering")
    return threshold(weekly.ACWI)


def confirm_calendar(weekly, monthly):
    """Reject compressed, misaligned or truncated holdout grids before inference."""
    h = SPEC["holdout"]
    for grid, freq, end, count in (
            (weekly, "W-FRI", h["last_week_ending"], h["scheduled_weeks"]),
            (monthly, "M", h["last_month"], h["scheduled_months"])):
        start_dates = pd.DatetimeIndex(grid.start_date)
        end_dates = pd.DatetimeIndex(grid.end_date)
        periods = pd.period_range(h["anchor"], end, freq=freq)
        if (len(grid) != count or start_dates[0] != pd.Timestamp(h["anchor"])
                or not start_dates[1:].equals(end_dates[:-1])
                or not start_dates.to_period(freq).equals(periods[:-1])
                or not end_dates.to_period(freq).equals(periods[1:])
                or not np.array_equal(grid.valid_fx, np.isfinite(grid.krw_per_usd))):
            raise ValueError("Holdout must include every scheduled " + freq + " pair")


def paired_grid(weekly, cutoff):
    """Fixed weight per pair. Retain masked weeks to preserve HAC lag distances."""
    fx = weekly.krw_per_usd.to_numpy()
    if not np.array_equal(weekly.valid_fx, np.isfinite(fx)):
        raise ValueError("Inconsistent FX flags")
    effects = paired_effects(weekly[list(trading.ASSETS)], fx)
    df = weekly[["start_date", "end_date", "valid_fx"]].copy()
    df["stress"] = stress_mask(weekly.ACWI, cutoff)
    for key, val in effects.items():
        df[key] = val
    return df


def ledger_metrics(ledger):
    """Observed KRW marks only. Missing month ends invalidate both adjoining pairs."""
    dates = pd.DatetimeIndex(ledger.date)
    wealth = ledger.krw.to_numpy(dtype=float)
    if (len(dates) < 2 or dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing
            or not np.isfinite(wealth[[0, -1]]).all() or np.isinf(wealth).any()
            or (wealth <= 0).any()):
        raise ValueError("Invalid KRW valuation history")
    months = dates.to_period("M")
    month_end = wealth[~months.duplicated(keep="last")]
    if len(month_end) != len(pd.period_range(months[0], months[-1], freq="M")):
        raise ValueError("Missing month")
    monthly = month_end[1:] / month_end[:-1] - 1
    eligible = monthly[np.isfinite(monthly)]
    observed = np.isfinite(wealth)
    nav, days = wealth[observed], dates[observed]
    loss = 1 - nav / np.maximum.accumulate(nav)
    trough = int(np.argmax(loss))
    peak = int(np.flatnonzero(nav[:trough+1] == nav[:trough+1].max())[-1])
    recovered = np.flatnonzero(nav[trough:] >= nav[peak])
    recovery_days = ((days[trough + recovered[0]] - days[trough]).days
                     if recovered.size else None)
    years = (dates[-1] - dates[0]).days / 365.25
    turnover = ledger.gross_usd / (2 * (ledger.usd + ledger.fee_usd))
    gap = (ledger.w_ACWI - trading.TARGET[0]).abs().to_numpy()
    return {
        "cagr": math.expm1(math.log(nav[-1] / nav[0]) / years),
        "max_drawdown": float(loss[trough]), "recovery_days": recovery_days,
        "monthly": monthly, "valid_months": len(eligible),
        "es90": expected_shortfall(eligible) if len(eligible) else None,
        "turnover_per_year": float(turnover.sum() / years),
        "trades": int((turnover > 1e-12).sum()),
        "max_gap_pp": float(100 * gap.max()),
        "outside_5pp_days": int((gap > .05 + 1e-12).sum()),
    }


def smoke():
    """Run the full policy/cost matrix on an invented series. No market IO."""
    check_protocol()
    dates = pd.bdate_range("2009-03-31", "2012-03-30")
    t = np.arange(len(dates))
    s = pd.DataFrame({"date": dates, "krw_per_usd": 1000. + t % 31})
    for j, key in enumerate(trading.ASSETS):
        s[key] = 100. + (40 if not j else 3) * np.sin(t / (30 + j))
    s.loc[s.date == "2010-12-31", "krw_per_usd"] = np.nan
    s["has_fx"] = s.krw_per_usd.notna()
    s["monthly_review"] = ~dates.to_period("M").duplicated(keep="last")
    s.loc[[0, len(s) - 1], "monthly_review"] = False
    s["quarterly_review"] = s.monthly_review & dates.month.isin([3, 6, 9, 12])
    s["possible_fill"] = s.monthly_review.shift(1, fill_value=False)
    for policy in trading.POLICIES:
        for bp in POLICY["cost_grid_bp"]:
            result = ledger_metrics(trading.ledger(s, policy, bp))
            if result["valid_months"] != 34 or not np.isfinite(result["cagr"]):
                raise ValueError("Synthetic path check failed")
    print(f"OK protocol {SPEC['version']} | synthetic only | "
          f"policies={len(trading.POLICIES)} | costs={len(POLICY['cost_grid_bp'])}")


if __name__ == "__main__":
    smoke()
