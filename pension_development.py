"""Step 6. Development-only analysis, using the frozen Step 5 estimators.

No downloader or holdout reader. All row-level outputs stay under data/local.
Run from the repository root. See docs/pension/06_Reproduction.md.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

import pension_data as data
import pension_evaluation as ev
import pension_paths as paths
import pension_protocol as p
import pension_rebalance as rb

DOC = p.ROOT / "docs" / "pension"
DEV = p.SPEC["development"]
COST = p.POLICY["base_cost_bp"]
ASSETS = list(rb.ASSETS)
WEIGHTS = dict(zip(ASSETS, rb.TARGET))
PRIOR = "38f1ed39dd9a1c30399421a577bb7a0b20976d67"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def close(x, y, reason, tol=1e-10):
    require(np.allclose(x, y, rtol=tol, atol=tol, equal_nan=True), reason)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def date_text(day):
    return pd.Timestamp(day).date().isoformat()


def verify_grid(s, w, m, marks):
    """Reject a sliced calendar, including one with matching row counts."""
    require((date_text(s.date.iloc[0]), date_text(s.date.iloc[-1])) ==
            (DEV["start"], DEV["end"]), "Wrong development period")
    for key, frame in (("weekly", w), ("monthly", m)):
        ref = marks[marks.frequency == key].reset_index(drop=True)
        for actual, expected in ((frame.start_date, ref.scheduled_date.iloc[:-1]),
                                 (frame.end_date, ref.scheduled_date.iloc[1:]),
                                 (frame.valid_fx, ref.exact_pair.iloc[1:])):
            require(np.array_equal(actual, expected), "Invalid " + key + " calendar or FX mask")
        require(frame.valid_fx.sum() == DEV[key + "_pairs_after_fx_filter"], "Wrong FX count")


def inputs(folder, alternate=False):
    ev.check_protocol()
    daily, marks = data.fx_panel()
    data.verify(data.public_files(daily, marks))
    ref = json.loads((DOC / "04_3_checks.json").read_text(encoding="utf-8"))
    expected = ref["source_manifest"]
    prices, meta, digest = data.verified_download(folder, daily)
    same = meta == expected
    require(same or alternate, "Snapshot differs. Use --alternate only for a separate development run.")
    require(same or digest != expected["prices_sha256"], "Conflicting metadata for original prices")
    tables = data.rebalance_tables(prices, daily, marks)
    pair_tables = data.exact_inputs(prices, daily, marks)
    if same:
        pair_ref = json.loads((DOC / "04_2_inputs.json").read_text(encoding="utf-8"))
        for group, audit in ((tables, ref), (pair_tables, pair_ref)):
            for name, frame in group.items():
                require(sha256(data.as_csv(frame)).hexdigest() == audit["files"][name]["sha256"],
                        "Rebuilt table differs from Step 4: " + name)
    s = tables["sessions.csv"]
    w, m = (ev.scheduled_pairs(s, freq) for freq in ("W-FRI", "M"))
    verify_grid(s, w, m, marks)
    # Independent exact-date tables from Step 4 must give identical returns.
    for key, grid in (("weekly", w), ("monthly", m)):
        pairs = pair_tables[key + "_pairs.csv"]
        for name in ASSETS + ["krw_per_usd"]:
            close(grid.loc[grid.valid_fx, name], pairs["end_" + name] / pairs["start_" + name] - 1,
                  "Return differs from exact pair " + name)
    provenance = dict(sample="development" if same else "alternate_development",
                      protocol=p.SPEC["version"], plan_commit=PRIOR, prices_sha256=digest,
                      sessions_sha256=sha256(data.as_csv(s)).hexdigest(),
                      fx_sha256=meta["fx_sha256"], start=DEV["start"], end=DEV["end"])
    return s, w, m, provenance


def krw(asset, fx):
    return (1. + asset) * (1. + fx) - 1.


def calibrate(s, w, m, provenance):
    """Compute every boundary from its own development grid, at full precision."""
    common = ev.scheduled_pairs(s.loc[s.has_fx], "W-FRI")
    require(len(common) == len(w) and common.valid_fx.all(), "Missing common week")
    local = krw(w.ACWI, w.krw_per_usd)
    cut = {"usd_week_10": ev.freeze_cutoff(w),
           "usd_week_05": p.threshold(w.ACWI, .05),
           "usd_week_15": p.threshold(w.ACWI, .15),
           "krw_week_10": p.threshold(local[w.valid_fx]),
           "usd_month_10": p.threshold(m.ACWI),
           "common_week_10": p.threshold(common.ACWI)}
    grids = {"usd_week": w, "krw_week": w.loc[w.valid_fx], "usd_month": m,
             "common_week": common}
    windows = {k: dict(n=len(g), first_start=date_text(g.start_date.iloc[0]),
                       last_end=date_text(g.end_date.iloc[-1])) for k, g in grids.items()}
    return dict(**provenance, method="linear", units="simple_return", windows=windows,
                cutoffs=cut), common


def diagnostics(grid, stress, effects):
    usable = stress & grid.valid_fx.to_numpy()
    missing = stress & ~grid.valid_fx.to_numpy()
    values = effects.IEF_effect_bp.to_numpy()[usable]
    return dict(total=len(grid), valid_fx=int(grid.valid_fx.sum()), stress=int(stress.sum()),
                missing_stress=int(missing.sum()), used=len(values),
                mean_bp=float(values.mean()) if len(values) else None)


def sensitivity(w, m, common, cut, df):
    results = {}
    for name, grid in (("usd_week_10", w), ("usd_week_05", w), ("usd_week_15", w),
                       ("krw_week_10", w), ("usd_month_10", m), ("common_week_10", common)):
        effects = df if grid is w else ev.paired_grid(grid, cut[name])
        if name == "krw_week_10":
            valid = grid.valid_fx.to_numpy()
            stress = np.zeros(len(w), dtype=bool)
            stress[valid] = p.stress_mask(krw(w.ACWI, w.krw_per_usd)[valid], cut[name])
        else:
            stress = p.stress_mask(grid.ACWI, cut[name])
        results[name] = diagnostics(grid, stress, effects)
    blocks = {}
    for n in p.PRIMARY["alternative_blocks"]:
        test = p.primary_test(df.IEF_effect_bp, df.stress, block=n)
        blocks[str(n)] = {k: test[k] for k in ("status", "interval_bp", "p")}
    return dict(definitions=results, block_weeks=blocks)


def allocation(s, w, m, common, cut):
    df = ev.paired_grid(w, cut["usd_week_10"])
    hit = df.stress & df.valid_fx
    normal = ~df.stress & df.valid_fx
    missing = df.stress & ~df.valid_fx
    require(hit.any() and normal.sum() >= 2, "Too few observations for a development summary")
    # Direct level ratio is an independent audit of currency attribution.
    levels = s.set_index("date")
    direct = levels.IEF * levels.krw_per_usd
    direct_ret = (direct.loc[w.end_date].to_numpy() / direct.loc[w.start_date].to_numpy() - 1)
    close(direct_ret, df.bond + df.fx + df.cross, "FX decomposition failed")
    f, b = df.fx[hit], df.bond[hit]
    aux = p.primary_test((df.fx - df.bond) * 1e4, df.stress)
    attribution = dict(bond_pp=100*b.mean(), fx_pp=100*f.mean(),
                       interaction_pp=100*(f*b).mean(), total_pp=100*direct_ret[hit].mean(),
                       difference_pp=100*(f-b).mean(),
                       interval_pp=([x/100 for x in aux["interval_bp"]] if aux["interval_bp"] else None),
                       both_down=int(((b < 0) & (f < 0)).sum()),
                       bond_down_fx_up=int(((b < 0) & (f > 0)).sum()),
                       bond_up_fx_down=int(((b > 0) & (f < 0)).sum()),
                       both_up=int(((b > 0) & (f > 0)).sum()),
                       zeros=int(((b == 0) | (f == 0)).sum()))
    test = p.primary_test(df.IEF_effect_bp, df.stress)
    leave = p.episode_sensitivity(df.IEF_effect_bp, df.stress)
    loo = [row["mean_without_bp"] for row in leave if row["mean_without_bp"] is not None]
    df["event"] = p.events(df.stress)
    test.update(largest_event_weeks=max(row["weeks"] for row in leave),
                without_event_range_bp=[min(loo), max(loo)] if loo else None,
                lower_loss=int((df.IEF_effect_bp[hit] > 0).sum()),
                higher_loss=int((df.IEF_effect_bp[hit] < 0).sum()),
                loss_ief_bp=1e4*(-df.base_krw[hit]).clip(lower=0).mean(),
                loss_bill_bp=1e4*(-df.IEF_to_BIL_krw[hit]).clip(lower=0).mean())
    close(test["mean_bp"], test["loss_bill_bp"] - test["loss_ief_bp"], "Loss identity failed")
    equity = krw(w.ACWI, df.fx)
    comparison = {}
    for asset in ("IEF", "GLD", "AGG"):
        r = krw(w[asset], df.fx)
        alt = df[asset + "_to_BIL_krw"]
        # Rebuild each BIL replacement as a stand-alone portfolio.
        weights = pd.Series(WEIGHTS)
        weights.BIL += weights[asset]
        weights[asset] = 0.
        close(alt, krw(w[ASSETS] @ weights, df.fx), "Replacement identity failed")
        d = df[asset + "_effect_bp"][hit].mean()
        comparison[asset] = dict(weight=WEIGHTS[asset], corr=equity[normal].corr(r[normal]),
            volatility_delta_bp=1e4*(alt[normal].std(ddof=1)-df.base_krw[normal].std(ddof=1)),
            joint_losses=int(((equity[hit] < 0) & (r[hit] < 0)).sum()),
            mean_bp=d, per_invested_bp=d/WEIGHTS[asset])
    omitted = w.loc[missing, "ACWI"] * 100
    count = dict(weekly=len(w), weekly_fx=int(w.valid_fx.sum()), monthly=len(m),
                 monthly_fx=int(m.valid_fx.sum()), normal=int(normal.sum()),
                 stress_missing=int(missing.sum()),
                 missing_stress_usd_pct=[round(omitted.min(), 2), round(omitted.max(), 2)]
                 if len(omitted) else None)
    out = dict(coverage=count, rq1=attribution, rq2=test, comparisons=comparison,
               sensitivity=sensitivity(w, m, common, cut, df))
    return out, df, pd.DataFrame(leave)


def audit_ledger(s, ledger, metrics, moves, policy, bp, *, expected_months=DEV["monthly_pairs_after_fx_filter"]):
    """Independently reconstruct pre-trade wealth and gross turnover each session."""
    value = ledger.usd.to_numpy()[:, None] * ledger[["w_" + a for a in ASSETS]].to_numpy()
    prices = s[ASSETS].to_numpy()
    before = np.vstack((np.array(rb.TARGET), value[:-1] * (prices[1:] / prices[:-1])))
    gross = np.abs(value - before).sum(axis=1)
    close(gross, ledger.gross_usd, "Gross turnover mismatch")
    close(gross * bp / 1e4, ledger.fee_usd, "Fee mismatch")
    close(before.sum(axis=1), ledger.usd + ledger.fee_usd, "Non-self-financing trade")
    close(value.sum(axis=1), ledger.usd, "Weight mismatch")
    close(ledger.usd * s.krw_per_usd, ledger.krw, "Incorrect FX mark")
    require(ledger.order_processed.equals(ledger.signal.shift(1, fill_value=False)),
            "Execution lag mismatch")
    require(not (ledger.order_processed & ~s.possible_fill).any(), "Unscheduled trade")
    monthly, growth = paths.replay(moves, policy, bp)
    close(metrics["monthly"], monthly, "Monthly returns differ from daily ledger")
    close(metrics["cagr"], growth, "CAGR differs from daily ledger")
    require(metrics["valid_months"] == expected_months, "Monthly coverage changed")


def backtests(s, *, expected_months=DEV["monthly_pairs_after_fx_filter"]):
    moves = paths.month_moves(s)
    rows, base, daily = [], {}, []
    for bp in p.POLICY["cost_grid_bp"]:
        for name in rb.POLICIES:
            book = rb.ledger(s, name, bp)
            met = ev.ledger_metrics(book)
            audit_ledger(s, book, met, moves, name, bp, expected_months=expected_months)
            met.pop("monthly")
            rows.append(dict(cost_bp=bp, policy=name, **met))
            if bp == COST:
                base[name] = met
                daily.append(book.assign(policy=name))
    intervals = paths.policy_intervals(s)
    if intervals["status"] == "secondary":
        close(intervals["es_delta"]["estimate"], base["quarter"]["es90"] - base["band"]["es90"],
              "ES contrast differs")
        close(intervals["growth_delta"]["estimate"], base["partial"]["cagr"] - base["band"]["cagr"],
              "CAGR contrast differs")
    summary = dict(cost_bp=COST, scenarios=len(rows), path_draws=p.POLICY["path_resamples"],
                   intervals=intervals, screen=paths.policy_screen(base, intervals))
    return summary, pd.DataFrame(rows), pd.concat(daily, ignore_index=True)


def compare_summary(observed, expected, key="root"):
    """Compare full output, allowing small numerical differences across platforms."""
    if isinstance(expected, dict):
        require(isinstance(observed, dict) and observed.keys() == expected.keys(), key + " fields")
        for field, value in expected.items():
            compare_summary(observed[field], value, key + "." + field)
    elif isinstance(expected, list):
        require(isinstance(observed, list) and len(observed) == len(expected), key + " length")
        for i, value in enumerate(expected):
            compare_summary(observed[i], value, f"{key}[{i}]")
    elif isinstance(expected, float):
        require(type(observed) in (int, float), key + " expected numeric value")
        close(observed, expected, key + " differs")
    else:
        require(type(observed) == type(expected) and observed == expected, key + " differs")


def check_local(dest, calibration, result, policies):
    for name, table in (("06_calibration.json", calibration), ("06_results.json", result)):
        compare_summary(json.loads(json_bytes(table)),
                        json.loads((dest / name).read_text(encoding="utf-8")), name)
    archived = pd.read_csv(dest / "06_policies.csv")
    require(list(archived.columns) == list(policies.columns), "Policy fields changed")
    compare_summary(json.loads(policies.to_json(orient="records", double_precision=14)),
                    archived.to_dict("records"), "06_policies.csv")


def run(folder, *, alternate=False, check=False):
    require(not (alternate and check), "An alternate run cannot verify the archived result")
    s, w, m, source = inputs(folder, alternate)
    calibration, common = calibrate(s, w, m, source)
    result, effects, leave = allocation(s, w, m, common, calibration["cutoffs"])
    result["rq3"], policies, books = backtests(s)
    result = dict(**source, **result)
    files = {"06_calibration.json": json_bytes(calibration), "06_results.json": json_bytes(result),
             "06_policies.csv": data.as_csv(policies, float_format="%.12f"),
             "weekly.csv": data.as_csv(w), "monthly.csv": data.as_csv(m),
             "weekly_common.csv": data.as_csv(common), "weekly_effects.csv": data.as_csv(effects),
             "leave_one_event.csv": data.as_csv(leave), "ledger_base.csv": data.as_csv(books)}
    dest = Path("data/local/step06") / (source["sample"] + "-" + source["prices_sha256"][:12])
    if check:
        require(dest.is_dir(), "Run the command once without --check to create a local reference")
        check_local(dest, calibration, result, policies)
        check_local(DOC, calibration, result, policies)
    data.save_local(dest, files)
    print(f"OK {source['sample']} | weekly={len(w)} | usable={result['rq2']['usable']} | "
          f"policies={len(policies)} | {dest.as_posix()}")
    if check:
        print("OK previous local development aggregates match")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Step 4 download-… directory")
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--check", action="store_true", help="Compare against a previous local run")
    flags.add_argument("--alternate", action="store_true", help="Permit a separate data vintage")
    args = parser.parse_args()
    try:
        run(args.folder, alternate=args.alternate, check=args.check)
    except (OSError, ValueError, KeyError, ArithmeticError) as error:
        print(f"ERROR | {error}", file=sys.stderr)
        sys.exit(1)
