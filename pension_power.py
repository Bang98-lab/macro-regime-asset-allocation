"""Reproducible operating characteristics under synthetic effects only."""
import argparse
from collections import Counter
import json

import numpy as np

from pension_protocol import PRIMARY, ROOT, SPEC, primary_test


def scenario(rng, n, probability, stay, cfg):
    # Start the chain and the AR(1) disturbance in their stationary marginals.
    enter = probability * (1 - stay) / (1 - probability)
    u = rng.random(n)
    stress = np.zeros(n, dtype=bool)
    stress[0] = u[0] < probability
    z = rng.standard_normal(n)
    rho = cfg["ar"]
    scale = np.sqrt(1 - rho ** 2)
    for i in range(1, n):
        stress[i] = u[i] < (stay if stress[i - 1] else enter)
        z[i] = rho * z[i - 1] + scale * z[i]
    observed = rng.random(n + 1) >= cfg["missing_endpoint_probability"]
    eligible = observed[1:] & observed[:-1]
    active = rng.random(n) >= cfg["zero_probability"]
    return stress, z, eligible, active


def simulate():
    cfg = SPEC["simulation"]
    n = SPEC["holdout"]["scheduled_weeks"]
    rows = []
    for case_id, (name, case) in enumerate(cfg["cases"].items()):
        rng = np.random.default_rng([cfg["seed"], case_id])
        counts = {mu: Counter() for mu in cfg["effect_bp"]}
        for trial in range(cfg["paths"]):
            stress, noise, ok, active = scenario(
                rng, n, case["stress_probability"], case["persistence"], cfg)
            # Matched paths and resampling indices for every injected effect.
            for mu, stats in counts.items():
                d = active * (mu / (1 - cfg["zero_probability"]) + cfg["nonzero_sd_bp"] * noise)
                d[~ok] = np.nan
                ans = primary_test(d, stress, seed=[cfg["seed"], case_id, trial, 1],
                                   draws=cfg["resamples"])
                stats["episodes"] += ans["episodes"]
                stats["usable"] += ans["usable"]
                if ans["p"] is None:
                    stats["deferred"] += 1
                elif ans["p"] <= PRIMARY["alpha_two_sided"]:
                    stats["rejected"] += 1
        for mu, c in counts.items():
            paths = cfg["paths"]
            estimated = paths - c["deferred"]
            rows.append(dict(case=name, effect_bp=mu, paths=paths,
                             mean_weeks=c["usable"]/paths, mean_events=c["episodes"]/paths,
                             deferred=c["deferred"], rejected=c["rejected"],
                             rate_all=c["rejected"]/paths,
                             rate_tested=round(c["rejected"]/estimated, 4) if estimated else None))
    return {"version": SPEC["version"], "synthetic_only": True, "weeks": n,
            "bootstrap_draws_per_path": cfg["resamples"], "seed": cfg["seed"], "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Reproduce the published synthetic table")
    result = parser.parse_args()
    if result.check:
        from pension_evaluation import check_protocol
        check_protocol()
        expected = json.loads((ROOT / "docs/pension/05_power.json").read_text(encoding="utf-8"))
        actual = simulate()
        if actual != expected:
            raise SystemExit("Synthetic power table differs from the published version")
        print(f"OK synthetic power | cases={len(SPEC['simulation']['cases'])} | rows={len(actual['rows'])}")
    else:
        print(json.dumps(simulate(), indent=2))
