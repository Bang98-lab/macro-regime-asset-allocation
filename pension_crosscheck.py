"""Independent check of the local development estimate and all 20 net CAGRs.

Uses Python's standard library. Consumes only the exact Step 4 sessions file.
See docs/pension/06_Reproduction.md. No code imports from the production model.
"""
import argparse
import csv
from datetime import date
from hashlib import sha256
import io
import json
import math
from pathlib import Path
from statistics import mean, quantiles

DOC = Path(__file__).resolve().parent / "docs" / "pension"
ASSETS = ("ACWI", "AGG", "IEF", "GLD", "BIL")
WEIGHTS = (.6, .1, .15, .1, .05)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def ratio(start, end, key):
    return float(end[key]) / float(start[key])


def check_loss(rows, *, cutoff=None):
    ends = {}
    for row in rows:
        # ISO weeks and W-FRI align on the US weekday session grid.
        ends[date.fromisoformat(row["date"]).isocalendar()[:2]] = row
    dates = list(ends.values())
    pairs = list(zip(dates, dates[1:]))
    returns = [ratio(a, b, "ACWI") - 1 for a, b in pairs]
    if cutoff is None:
        cutoff = quantiles(returns, n=10, method="inclusive")[0]
    losses = []
    for (a, b), r in zip(pairs, returns):
        if r >= 0 or r > cutoff or not a["krw_per_usd"] or not b["krw_per_usd"]:
            continue
        multiples = [ratio(a, b, key) * ratio(a, b, "krw_per_usd") for key in ASSETS]

        def loss(weights):
            return max(0., 1 - math.fsum(w*v for w, v in zip(weights, multiples))) * 1e4

        losses.append(loss((.6, .1, 0., .1, .2)) - loss(WEIGHTS))
    return cutoff, len(losses), mean(losses)


def after_fees(values, goal, rate):
    """Bisection on post-trade wealth, independent of the ledger's fixed-point solver."""
    before = sum(values)
    left, right = 0., before
    for _ in range(64):
        mid = (left + right) / 2
        fees = rate * sum(abs(v - g * mid) for v, g in zip(values, goal))
        if mid + fees > before:
            right = mid
        else:
            left = mid
    return (left + right) / 2


def net_cagr(rows, policy, cost_bp):
    units = [w / float(rows[0][k]) for w, k in zip(WEIGHTS, ASSETS)]
    goal = None
    for i, row in enumerate(rows):
        values = [u * float(row[k]) for u, k in zip(units, ASSETS)]
        nav = sum(values)
        if goal is not None:
            nav = after_fees(values, goal, cost_bp / 10000)
            values = [g*nav for g in goal]
            units = [v / float(row[k]) for v, k in zip(values, ASSETS)]
            goal = None
        if i in (0, len(rows)-1) or row["date"][:7] == rows[i+1]["date"][:7]:
            continue
        if policy == "quarter" and int(row["date"][5:7]) % 3 == 0:
            goal = WEIGHTS
        high = .63 if policy == "asymmetric" else .65
        if policy in ("band", "partial", "asymmetric") and not .55 <= values[0]/nav <= high:
            goal = WEIGHTS if policy != "partial" else [(w+v/nav)/2 for w, v in zip(WEIGHTS, values)]
    days = (date.fromisoformat(rows[-1]["date"]) - date.fromisoformat(rows[0]["date"])).days
    return (nav * ratio(rows[0], rows[-1], "krw_per_usd")) ** (365.25/days) - 1


def verify(path):
    raw = path.read_bytes()
    spec = json.loads((DOC / "05_protocol.json").read_text(encoding="utf-8"))
    require(sha256(raw).hexdigest() == spec["development"]["session_file_sha256"],
            "Expected the original development sessions.csv")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    cutoff, used, effect = check_loss(rows)
    output = Path("data/local/step06") / ("development-" + json.loads(
        (DOC / "04_3_checks.json").read_text(encoding="utf-8"))["source_manifest"]["prices_sha256"][:12])
    cal = json.loads((output / "06_calibration.json").read_text(encoding="utf-8"))
    local = json.loads((output / "06_results.json").read_text(encoding="utf-8"))["rq2"]
    require(abs(cutoff - cal["cutoffs"]["usd_week_10"]) < 1e-14, "Cutoff mismatch")
    require(used == local["usable"] and abs(effect - local["mean_bp"]) < 1e-9,
            "Loss mismatch")
    with (output / "06_policies.csv").open(encoding="utf-8", newline="") as file:
        policies = list(csv.DictReader(file))
    require(len(policies) == 20, "Expected 20 scenarios")
    for scenario in policies:
        cagr = net_cagr(rows, scenario["policy"], int(scenario["cost_bp"]))
        require(abs(cagr - float(scenario["cagr"])) < 1e-10, "Net CAGR mismatch")
    print(f"OK independent check | usable={used} | effect_bp={effect:.6f} | cagr={len(policies)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sessions", type=Path)
    verify(parser.parse_args().sessions)
