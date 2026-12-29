"""Check the committee memo's descriptive diagnostics without refitting policies."""
import argparse
from decimal import Decimal
import csv
import json
from pathlib import Path

import exchange_calendars as xc
import pandas as pd

ROOT = Path(__file__).resolve().parent
DOC = ROOT / "docs" / "pension"
OUTPUT = DOC / "08_diagnostics.json"
FIGURE = DOC / "08_trading.svg"
PERIODS = {"06": ("2008-03-31", "2017-12-29", "development-4427c2b3f67e"),
           "07": ("2017-12-29", "2025-12-31", "holdout-5c385c39f333")}
COSTS = (0, 5, 10, 25)
POLICIES = ("hold", "quarter", "band", "partial", "asymmetric")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def policy_rows(code):
    with (DOC / f"{code}_policies.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    lookup = {(r["policy"], int(r["cost_bp"])): r for r in rows}
    expected = {(p, c) for p in POLICIES for c in COSTS}
    check(set(lookup) == expected and len(lookup) == len(rows), "Unexpected policy grid")
    return lookup


def cost_effect(rows):
    """Difference in CAGR spreads when the cost assumption changes, in annual bp."""
    def gap(c):
        return (Decimal(rows["band", c]["cagr"]) - Decimal(rows["quarter", c]["cagr"])) * 10000

    return [{"cost_bp": c, "band_minus_quarter_bp": float(gap(c)),
             "change_from_zero_cost_bp": float(gap(c) - gap(0))} for c in COSTS]


def runs(weights):
    """Consecutive out-of-range closes on a complete exchange calendar. Ties go to the first."""
    check(weights.index.is_unique and weights.index.is_monotonic_increasing and
          weights.between(0, 1).all(), "Invalid daily stock weights")
    outside = (weights - .60).abs() > .05 + 1e-12
    groups = [s for _, s in weights[outside].groupby((~outside).cumsum())]
    result = {"days": int(outside.sum()), "runs": len(groups), "longest": 0}
    if groups:
        block = max(groups, key=len)
        result.update(longest=len(block), first=block.index[0].date().isoformat(),
                      last=block.index[-1].date().isoformat())
    return result


def read_ledger(code, rows):
    start, end, name = PERIODS[code]
    dates = xc.get_calendar("XNYS", start=start, end=end).sessions
    ledger = pd.read_csv(ROOT / "data" / "local" / f"step{code}" / name / "ledger_base.csv",
                         parse_dates=["date"])
    check(len(ledger) == len(dates) * len(POLICIES) and set(ledger.policy) == set(POLICIES),
          "Missing or unexpected policy records")
    out = {}
    for policy in POLICIES:
        g = ledger[ledger.policy == policy].set_index("date")
        check(g.index.equals(dates), "Missing or misordered trading sessions")
        summary = runs(g.w_ACWI)
        check(summary["days"] == int(rows[policy, 5]["outside_5pp_days"]), "Wrong daily count")
        check(int((g.gross_usd > 1e-12).sum()) == int(rows[policy, 5]["trades"]), "Wrong trades")
        check((g.fee_usd - .0005 * g.gross_usd).abs().max() < 1e-10, "Wrong fee assumption")
        if code == "07" and policy == "band":
            # Confirm the operational example without publishing individual portfolio marks.
            end_of_run = pd.Timestamp(summary["last"])
            next_day = dates[dates.get_loc(end_of_run) + 1]
            block = g.loc[summary["first"]:end_of_run]
            check((block.w_ACWI > .65).all() and g.loc[end_of_run, "signal"] and
                  g.loc[next_day, "order_processed"] and abs(g.loc[next_day, "w_ACWI"] - .6) < 1e-12,
                  "Recheck the April 2021 example")
            summary["restored_on"] = next_day.date().isoformat()
        out[policy] = summary
    return out


def validate_runs(summary, rows):
    check(set(summary) == set(POLICIES), "Missing policy")
    for p, r in summary.items():
        n = int(rows[p, 5]["outside_5pp_days"])
        check(r["days"] == n and 1 <= r["runs"] <= n and
              r["longest"] + r["runs"] - 1 <= n <= r["longest"] * r["runs"],
              "Inconsistent duration summary")
        check(r["first"] <= r["last"], "Reversed dates")


def figure(rows, summary):
    """One shared scale starting at zero. All four bars count trading sessions."""
    ink, muted, teal = "#153347", "#526677", "#086a65"
    def label(x, y, value, size=22, color=ink, weight=400, anchor="start"):
        return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                f'font-weight="{weight}" text-anchor="{anchor}">{value}</text>')

    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 260" '
             'role="img" aria-labelledby="t d" lang="ko">',
             '<title id="t">거래한 날과 주식 비중이 55~65% 밖에 머문 날</title>',
             '<desc id="d">왼쪽은 실제 매매가 발생한 거래일, 오른쪽은 주식 비중이 범위를 벗어난 거래일이다.</desc>',
             '<rect width="1120" height="260" rx="12" fill="#f4f8f9"/>',
             '<g font-family="Noto Sans CJK KR, Malgun Gothic, Apple SD Gothic Neo, sans-serif">',
             label(30, 46, "2018~2025년", 22, muted),
             label(225, 46, "매매일 수", 25, ink, 700),
             label(680, 46, "범위 이탈일 수", 25, ink, 700)]
    for p, title, y, color in [("quarter", "분기 복원", 79, "#49687f"), ("band", "월말 밴드", 151, teal)]:
        parts.append(label(30, y + 26, title, 24, ink, 700))
        for x, value in ((225, int(rows[p, 5]["trades"])), (680, summary[p]["days"])):
            check(0 <= value <= 70, "Revise the common 0–70 day axis")
            parts += [f'<rect x="{x}" y="{y}" width="315" height="32" rx="3" fill="#dfe9ed"/>',
                      f'<rect x="{x}" y="{y}" width="{4.5*value}" height="32" rx="3" fill="{color}"/>',
                      label(x + 385, y + 26, f"{value}일", 25, color, 700, "end")]
    parts += [label(30, 232, "두 축 모두 0~70거래일  ·  종가 기준 주식 비중 55% 미만 또는 65% 초과  ·  편도 비용 5bp", 19, muted),
              '</g></svg>']
    return "\n".join(parts) + "\n"


def audit(ledgers=False, write=False):
    check(not write or ledgers, "Writing requires both local ledgers")
    public = {} if write else json.loads(OUTPUT.read_text(encoding="utf-8"))
    result = {}
    for code in PERIODS:
        rows = policy_rows(code)
        durations = read_ledger(code, rows) if ledgers else public[code]["outside_55_65_at_close"]
        validate_runs(durations, rows)
        result[code] = {"annual_cagr_spread": cost_effect(rows), "outside_55_65_at_close": durations}
    svg = figure(policy_rows("07"), result["07"]["outside_55_65_at_close"])
    if write:
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        FIGURE.write_text(svg, encoding="utf-8")
    else:
        check(result == public, "Memo diagnostics differ")
        check(svg == FIGURE.read_text(encoding="utf-8"), "Memo graphic differs")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledgers", action="store_true", help="Recompute runs from both original ledgers")
    parser.add_argument("--write", action="store_true", help="Regenerate published aggregates and figure")
    args = parser.parse_args()
    audit(args.ledgers, args.write)
    print("OK committee diagnostics |", "daily ledgers" if args.ledgers else "public tables only")
