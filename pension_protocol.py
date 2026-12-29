"""Step 5 protocol functions. Importing this module never loads prices."""
from pathlib import Path
import json
import math

import numpy as np

ROOT = Path(__file__).resolve().parent
SPEC = json.loads((ROOT / "docs/pension/05_protocol.json").read_text(encoding="utf-8"))
PRIMARY = SPEC["primary"]
POLICY = SPEC["rebalance"]


def _series(x, *, missing=False):
    x = np.asarray(x, dtype=float)
    if x.ndim != 1 or not x.size or np.isinf(x).any() or (not missing and np.isnan(x).any()):
        raise ValueError("Expected one complete numeric series on the scheduled grid")
    return x


def threshold(development_returns, q=PRIMARY["quantile"]):
    """Use the entire scheduled USD development grid, before any FX filter."""
    a = _series(development_returns)
    if np.any(a <= -1) or not 0 < q < 1:
        raise ValueError("Invalid simple returns or quantile")
    return float(np.quantile(a, q, method=PRIMARY["quantile_method"]))


def stress_mask(usd_returns, cutoff):
    a = _series(usd_returns)
    if np.any(a <= -1) or not np.isfinite(cutoff):
        raise ValueError("Invalid USD return or cutoff")
    return (a < 0) & (a <= cutoff)


def paired_effects(usd, fx):
    """A fixed-start comparison. USD columns must follow SPEC['assets'].

    fx is a vector of spot returns. Missing FX remains NaN. Account losses
    are positive parts. Effects in bp are always bill loss minus base loss.
    """
    usd = np.asarray(usd, dtype=float)
    fx = _series(fx, missing=True)
    w = np.array(SPEC["weights"])
    if (usd.shape != (len(fx), len(w)) or not np.isfinite(usd).all()
            or (usd <= -1).any() or (fx <= -1).any()):
        raise ValueError("Invalid paired return inputs")
    names = SPEC["assets"]
    base = usd @ w
    krw = base + (1 + base) * fx
    bond = usd[:, names.index("IEF")]
    out = {"bond": bond, "fx": fx, "cross": bond * fx, "base_krw": krw}
    for name in ("IEF", "AGG", "GLD"):
        i = names.index(name)
        alt = base + w[i] * (usd[:, names.index("BIL")] - usd[:, i])
        alt_krw = alt + (1 + alt) * fx
        out[name + "_to_BIL_krw"] = alt_krw
        out[name + "_effect_bp"] = 1e4 * (np.maximum(-alt_krw, 0) - np.maximum(-krw, 0))
    return out


def events(stress):
    """IDs on the full calendar. Separate episodes after two clean weeks."""
    s = np.asarray(stress)
    if s.ndim != 1 or s.dtype != bool:
        raise ValueError("Stress indicators must be boolean")
    hit = np.flatnonzero(s)
    ids = np.zeros(s.size, dtype=int)
    if len(hit):
        ids[hit] = np.cumsum(np.r_[True, np.diff(hit) > PRIMARY["event_gap_weeks"]])
    return ids


def _mean_se(x):
    """Calendar HAC for a conditional mean, with NaN outside eligible stress weeks."""
    keep = np.isfinite(x)
    n = keep.sum(axis=-1)
    denom = np.maximum(n, 1)
    obs = np.where(keep, x, 0.)
    mean = obs.sum(axis=-1) / denom
    score = obs - mean[..., None] * keep
    var = np.einsum("...i,...i->...", score, score)
    lags = PRIMARY["hac_lags"]
    for k in range(1, lags + 1):
        cross = np.einsum("...i,...i->...", score[..., k:], score[..., :-k])
        var += 2 * (1 - k / (lags + 1)) * cross
    se = np.sqrt(np.maximum(var, 0.)) / denom
    return mean, np.where((n >= 2) & (se > 1e-12), se, np.nan)


def block_indices(rng, n, length, count):
    """Non-circular moving blocks. No wrapping the final date to the first."""
    if not 1 <= length <= n or count < 1:
        raise ValueError("Invalid resampling dimensions")
    starts = rng.integers(n - length + 1, size=(count, math.ceil(n / length)))
    return (starts[..., None] + np.arange(length)).reshape(count, -1)[:, :n]


def primary_test(effects_bp, stress, *, seed=PRIMARY["seed"],
                 draws=PRIMARY["resamples"], block=PRIMARY["block_weeks"]):
    """Paired moving-block bootstrap-t. Never pass a compressed list of crashes."""
    d = _series(effects_bp, missing=True)
    ids = events(stress)
    if d.shape != ids.shape or block < 1 or draws < 1:
        raise ValueError("Invalid calendar or bootstrap parameters")
    hit = (ids > 0) & np.isfinite(d)
    n = int(hit.sum())
    clusters = np.unique(ids[hit])
    x = np.where(hit, d, np.nan)
    result = dict(status="descriptive", stress_total=int((ids > 0).sum()),
                  usable=n, episodes=len(clusters), zeros=int((x == 0).sum()),
                  mean_bp=float(x[hit].mean()) if n else None, interval_bp=None, p=None)
    if n < PRIMARY["min_stress_weeks"] or len(clusters) < PRIMARY["min_events"]:
        return dict(result, reason="insufficient_events")
    mean, se = _mean_se(x)
    if not np.isfinite(se):
        return dict(result, reason="zero_variation")
    rng = np.random.default_rng(seed)
    t = []
    for start in range(0, draws, 512):
        idx = block_indices(rng, len(x), block, min(512, draws - start))
        m, s = _mean_se(x[idx])
        t.extend(np.abs((m - mean) / s))
    valid = np.sort(np.asarray(t)[np.isfinite(t)])
    b = len(valid)
    result["valid"] = b
    alpha = PRIMARY["alpha_two_sided"]
    rank = math.ceil((1 - alpha) * (b + 1)) - 1
    if b < PRIMARY["min_valid_fraction"] * draws or rank >= b:
        return dict(result, reason="unstable_bootstrap")
    half = valid[rank] * se
    p = (1 + int(np.count_nonzero(valid >= abs(mean / se)))) / (b + 1)
    return dict(result, status="estimated", p=p, se_bp=float(se),
                interval_bp=[float(mean - half), float(mean + half)],
                material=bool(mean - half > PRIMARY["material_reduction_bp"]))


def episode_sensitivity(effects_bp, stress):
    """Leave out one episode at a time, keeping the original event definitions."""
    d = _series(effects_bp, missing=True)
    ids = events(stress)
    if d.shape != ids.shape:
        raise ValueError("Calendar mismatch")
    good = (ids > 0) & np.isfinite(d)
    result = []
    for i in np.unique(ids[good]):
        rest = d[good & (ids != i)]
        result.append({"event": int(i), "weeks": int(np.sum(good & (ids == i))),
                       "mean_without_bp": float(rest.mean()) if rest.size else None})
    return result


def expected_shortfall(returns, fraction=POLICY["tail_fraction"]):
    """Negative lower-tail mean, including a fractional boundary observation."""
    ordered = np.sort(_series(returns))
    if not 0 < fraction <= 1:
        raise ValueError("Invalid tail fraction")
    size = len(ordered) * fraction
    whole = int(size)
    loss = ordered[:whole].sum()
    if whole < len(ordered):
        loss += (size - whole) * ordered[whole]
    return -float(loss / size)
