"""Paired RQ3 sensitivity intervals. Use only on a validated, single sample.

No data readers. The engine stores two price moves per month because the
only possible trade is at its first close, from a preceding month-end signal.
Daily drawdown and time outside the band still require the daily ledger.
"""
import numpy as np
import pandas as pd

import pension_rebalance as rb
from pension_protocol import POLICY, expected_shortfall


def month_moves(sessions):
    """Keep each first trading close, month-end, and spot observation mask."""
    dates = pd.DatetimeIndex(sessions.date)
    tag = dates.to_period("M")
    end = np.flatnonzero(~tag.duplicated(keep="last"))
    if (len(end) < 2 or end[0] != 0 or dates.hasnans or dates.has_duplicates
            or not dates.is_monotonic_increasing or np.any(np.diff(end) < 2)
            or not tag.unique().equals(pd.period_range(tag[0], tag[-1], freq="M"))
            or dates[0].month % 3 != 0 or dates[-1].month % 3 != 0):
        raise ValueError("Expected an initial quarter-end and complete subsequent months")
    if (not np.array_equal(np.flatnonzero(sessions.monthly_review), end[1:-1])
            or not np.array_equal(np.flatnonzero(sessions.quarterly_review), end[3:-1:3])
            or not np.array_equal(np.flatnonzero(sessions.possible_fill), end[1:-1] + 1)):
        raise ValueError("Unexpected policy calendar")
    fx = sessions.krw_per_usd.to_numpy(dtype=float)[end]
    p = sessions[list(rb.ASSETS)].to_numpy(dtype=float)
    if (not np.isfinite(p).all() or (p <= 0).any() or np.isinf(fx).any()
            or not np.isfinite(fx[[0, -1]]).all() or (fx <= 0).any()
            or not np.array_equal(np.isfinite(fx), sessions.has_fx.to_numpy()[end])):
        raise ValueError("Invalid price or FX endpoint")
    first = p[end[:-1] + 1]
    return first / p[end[:-1]], p[end[1:]] / first, fx, (dates[-1] - dates[0]).days / 365.25


def sample_blocks(fx, rng):
    """Choose whole market blocks, starting after a quarter end, for ALL policies."""
    width = POLICY["block_months"]
    blocks = []
    for i in range(0, len(fx) - 1, width):
        size = min(width, len(fx) - 1 - i)
        starts = np.arange(0, len(fx) - size, 3)
        eligible = starts[np.isfinite(fx[starts]) & np.isfinite(fx[starts + size])]
        if len(eligible) < 2:
            raise ValueError("Insufficient FX-complete block boundaries")
        blocks.append((int(rng.choice(eligible)), size))
    return blocks


def stitch(moves, blocks):
    """Rebase spot at block boundaries without filling interior missing marks."""
    first, rest, fx, years = moves
    idx, spots = [], [1.]
    for start, width in blocks:
        if (start % 3 or width <= 0 or width % 3 or start < 0 or start + width >= len(fx)
                or not np.isfinite(fx[[start, start + width]]).all()):
            raise ValueError("Invalid quarter-aligned block")
        idx.extend(range(start, start + width))
        spots.extend(spots[-1] * fx[start + 1:start + width + 1] / fx[start])
    if len(idx) != len(first):
        raise ValueError("Wrong resampled horizon")
    return first[idx], rest[idx], np.array(spots), years


def replay(moves, policy, bp):
    """Carry holdings and signals through seams. No resetting between blocks."""
    first, rest, fx, years = moves
    values = np.array(rb.TARGET)
    wealth = [1.]
    for m, (entry, remainder) in enumerate(zip(first, rest, strict=True)):
        pending = rb.decision(policy, values / values.sum(), m % 3 == 0) if m else None
        values *= entry
        if pending is not None:
            values, _, _ = rb.allocate(values, pending, bp / 10000)
        values *= remainder
        wealth.append(values.sum())
    krw = fx * wealth
    returns = krw[1:] / krw[:-1] - 1
    return returns, (krw[-1] / krw[0]) ** (1 / years) - 1


def policy_intervals(sessions, *, draws=POLICY["path_resamples"]):
    """Secondary estimates only. Report no interval for sparse or degenerate data."""
    moves = month_moves(sessions)
    rng = np.random.default_rng(POLICY["seed"])
    bp = POLICY["base_cost_bp"]
    minimum = POLICY["min_valid_months"]

    def compare(path):
        q, _ = replay(path, "quarter", bp)
        b, full = replay(path, "band", bp)
        _, partial = replay(path, "partial", bp)
        mask = np.isfinite(q) & np.isfinite(b)
        if mask.sum() < minimum:
            return None
        return expected_shortfall(q[mask]) - expected_shortfall(b[mask]), partial - full

    point = compare(moves)
    if point is None:
        return {"status": "descriptive", "reason": "sparse_months"}
    results = []
    for _ in range(draws):
        try:
            block = sample_blocks(moves[2], rng)
        except ValueError:
            return {"status": "descriptive", "reason": "insufficient_blocks"}
        estimate = compare(stitch(moves, block))
        if estimate is not None:
            results.append(estimate)
    if draws < 100 or len(results) < .95 * draws:
        return {"status": "descriptive", "reason": "insufficient_paths", "valid": len(results)}
    out = {"status": "secondary", "valid": len(results)}
    for key, est, sample in zip(("es_delta", "growth_delta"), point, np.array(results).T):
        ci = np.quantile(sample, [.025, .975], method="linear")
        out[key] = {"estimate": float(est), "interval": ci.tolist() if np.ptp(ci) > 1e-12 else None}
    return out


def policy_screen(metrics, intervals):
    """Secondary decision diagnostics under the assumed base cost, never a ranking."""
    if intervals["status"] != "secondary":
        return {"status": "descriptive"}
    partial, band = metrics["partial"], metrics["band"]
    if min(partial["valid_months"], band["valid_months"]) < POLICY["min_valid_months"]:
        return {"status": "descriptive"}
    ci_g = intervals["growth_delta"]["interval"]
    ci_b = intervals["es_delta"]["interval"]
    checks = {
        "growth_margin": None if ci_g is None else ci_g[0] > -POLICY["annual_margin_bp"] / 1e4,
        "turnover_lower": partial["turnover_per_year"] < band["turnover_per_year"],
        "es_budget": partial["es90"] - band["es90"] <= POLICY["max_es_increase_bp"] / 1e4,
        "weight_budget": partial["max_gap_pp"] <= POLICY["max_weight_gap_pp"] + 1e-10,
    }
    return {"status": "secondary", "band_es_lower": None if ci_b is None else ci_b[0] > 0,
            "partial_checks": checks,
            "partial_candidate": None if ci_g is None else all(checks.values())}
