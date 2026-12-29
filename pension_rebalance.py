"""Development mechanics, not calibrated on returns. Use adjusted-price units.

The ledger starts invested, in USD. A decision at close t fixes target
weights for the next session's close. Costs apply to both buys and sells.
"""
import numpy as np
import pandas as pd

from pension_protocol import POLICY, SPEC

ASSETS = tuple(SPEC["assets"])
TARGET = tuple(SPEC["weights"])
POLICIES = tuple(POLICY["policies"])


def decision(policy, weights, quarter):
    """Called only at month ends, excluding initial and terminal dates."""
    if policy not in POLICIES:
        raise ValueError("Unknown policy")
    if policy == "hold" or (policy == "quarter" and not quarter):
        return None
    high = POLICY["asymmetric_upper" if policy == "asymmetric" else "upper"]
    if policy != "quarter" and POLICY["lower"] - 1e-12 <= weights[0] <= high + 1e-12:
        return None
    target = np.array(TARGET)
    if policy == "partial":
        return weights + POLICY["partial_fraction"] * (target - weights)
    return target


def allocate(values, target, rate):
    """Solve wealth after fees = pretrade wealth - rate * gross traded value."""
    before = values.sum()
    after = before
    for _ in range(60):
        new = after * target
        gross = np.abs(new - values).sum()
        residual = before - rate * gross - after
        if abs(residual) <= 1e-12 * before:
            return new, gross, rate * gross
        after += residual
    raise ArithmeticError("Trade did not balance")


def ledger(sessions, policy, cost_bps, initial_usd=1.0):
    """Simulate a validated sessions table. No optimization or policy ranking."""
    if policy not in POLICIES or not 0 <= cost_bps < 10000:
        raise ValueError("Invalid policy or cost")
    if not np.isfinite(initial_usd) or initial_usd <= 0:
        raise ValueError("Invalid initial wealth")
    dates = pd.DatetimeIndex(sessions.date)
    prices = sessions[list(ASSETS)].to_numpy(dtype=float)
    if (len(dates) < 2 or dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing
            or not np.isfinite(prices).all() or (prices <= 0).any()):
        raise ValueError("Invalid dates or prices")
    for col in ("monthly_review", "quarterly_review", "possible_fill", "has_fx"):
        if sessions[col].dtype != bool:
            raise ValueError("Invalid calendar flags")
    flags = sessions.monthly_review
    if (flags.iloc[0] or flags.iloc[-1] or (sessions.quarterly_review & ~flags).any()
            or not flags.shift(1, fill_value=False).equals(sessions.possible_fill)):
        raise ValueError("Inconsistent trading calendar")
    fx = sessions.krw_per_usd.to_numpy(dtype=float)
    if (not np.array_equal(~np.isnan(fx), sessions.has_fx)
            or np.isinf(fx).any() or (fx <= 0).any()):
        raise ValueError("Invalid FX mask or values")

    holdings = initial_usd * np.array(TARGET) / prices[0]
    pending = None
    rows = []
    for i, day in enumerate(dates):
        values = holdings * prices[i]
        gross = fee = 0.0
        filled = pending is not None
        if filled:
            values, gross, fee = allocate(values, pending, cost_bps / 10000)
            holdings = values / prices[i]
        wealth = values.sum()
        weights = values / wealth
        pending = (decision(policy, weights, sessions.quarterly_review.iloc[i])
                   if flags.iloc[i] else None)
        rows.append((day, wealth, wealth * fx[i], pending is not None,
                     filled, gross, fee, *weights))
    return pd.DataFrame(rows, columns=["date", "usd", "krw", "signal", "order_processed",
                                      "gross_usd", "fee_usd", *["w_" + a for a in ASSETS]])
