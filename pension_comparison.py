"""Validate and plot the published development and holdout aggregates, offline."""
import argparse
import json
from xml.sax.saxutils import escape

import pandas as pd

import pension_exhibit as exhibit
import pension_holdout as hold
from pension_development import DOC, require, close


def read_both():
    config, dev = exhibit.read_public()
    hold.verify()
    results = json.loads((DOC / "07_results.json").read_text(encoding="utf-8"))
    inputs = hold.reference()
    require(results["sample"] == "holdout" and results["start"] == hold.START
            and results["end"] == str(hold.END.date()), "Sample mismatch")
    for key in ("prices_sha256", "fx_sha256", "calibration_sha256"):
        require(inputs[key] == results[key], "Input mismatch: " + key)
    require(results["calibration_sha256"] == hold.CAL_SHA, "Changed cutoff file")
    a, b, c = results["rq1"], results["rq2"], results["rq3"]
    coverage = results["coverage"]
    for key in ("weekly", "monthly"):
        require(coverage[key] == inputs["calendar"][key]["pairs"] and
                coverage[key + "_fx"] == inputs["calendar"][key]["valid"], "Bad FX count")
    require(coverage["normal"] + b["usable"] == coverage["weekly_fx"] and
            b["usable"] + coverage["stress_missing"] == b["stress_total"] and
            b["lower_loss"] + b["higher_loss"] + b["zeros"] == b["usable"], "Bad stress count")
    close(a["bond_pp"] + a["fx_pp"] + a["interaction_pp"], a["total_pp"], "Bad attribution")
    close(b["loss_bill_bp"] - b["loss_ief_bp"], b["mean_bp"], "Bad replacement effect")
    post = results["exploratory"]
    close((b["lower_loss"] * post["smaller_loss_mean_bp"] +
           b["higher_loss"] * post["larger_loss_mean_bp"]) / b["usable"],
          b["mean_bp"], "Conditional effects do not reconcile")
    require(b["status"] == "estimated" and b["material"] ==
            (b["interval_bp"][0] > config["primary"]["material_reduction_bp"]), "Bad inference flag")
    table = pd.read_csv(DOC / "07_policies.csv")
    cfg = config["rebalance"]
    require(set(zip(table.policy, table.cost_bp)) ==
            {(name, bp) for name in cfg["policies"] for bp in cfg["cost_grid_bp"]} and
            len(table) == c["scenarios"] == 20 and table.valid_months.eq(coverage["monthly_fx"]).all(),
            "Cost grid mismatch")
    base = table[table.cost_bp == cfg["base_cost_bp"]].set_index("policy")
    close(base.at["quarter", "es90"] - base.at["band", "es90"],
          c["intervals"]["es_delta"]["estimate"], "ES mismatch")
    close(base.at["partial", "cagr"] - base.at["band", "cagr"],
          c["intervals"]["growth_delta"]["estimate"], "Growth mismatch")
    require(hold.dev.paths.policy_screen(base.to_dict("index"), c["intervals"]) == c["screen"],
            "Screen mismatch")
    return config, dev, results


def graph(config, dev, test):
    factor = config["reference_krw"] / 1e8
    minimum = config["primary"]["material_reduction_bp"] * factor
    ink, muted, teal, orange = "#152f44", "#506577", "#006e63", "#a44914"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 414" role="img" '
           'aria-labelledby="title desc" lang="ko">',
           '<title id="title">중기국채 보유로 줄어든 급락 주 평균 원화 손실</title>',
           '<desc id="desc">개발 구간의 95% 신뢰구간은 0을 넘었다. 검증 구간은 0을 포함했다.</desc>',
           '<rect width="1120" height="414" rx="14" fill="#f7fafb"/>',
           '<g font-family="Noto Sans CJK KR, Malgun Gothic, Apple SD Gothic Neo, sans-serif">']

    def label(x, y, text, size=18, color=ink, anchor="start", weight=400):
        out.append(f'<text x="{x:g}" y="{y}" font-size="{size}" fill="{color}" '
                   f'text-anchor="{anchor}" font-weight="{weight}">{escape(text)}</text>')

    def line(x1, y1, x2, y2, color, width=1, dash=False):
        more = ' stroke-dasharray="5 4"' if dash else ''
        out.append(f'<line x1="{x1:.1f}" y1="{y1}" x2="{x2:.1f}" y2="{y2}" '
                   f'stroke="{color}" stroke-width="{width}"{more}/>')

    def scale(v):
        return 367 + .274*v

    label(30, 47, "미국 중기국채 보유로 줄어든 급락 주 평균 손실", 27, weight=700)
    label(1088, 45, "100억 원 계정   /   단위  만 원", 17, muted, "end")
    line(30, 71, 1090, 71, "#c4d2db")
    label(30, 107, "표본과 급락 주 수", 16, muted)
    label(scale(0), 107, "차이 없음", 16, ink, "middle", 600)
    label(scale(minimum), 107, "최소 개선액", 16, orange, "middle", 600)
    label(1087, 107, "평균   [95% 신뢰구간]", 16, muted, "end")
    out.append('<rect x="16" y="217" width="1088" height="84" rx="7" fill="#e4f3ef"/>')
    for tick in (-500, 0, 500, 1000, 1500):
        color = orange if tick == minimum else ink if not tick else "#b5c3cb"
        line(scale(tick), 122, scale(tick), 313, color, 2 if tick in (0, minimum) else 1, tick == minimum)
        label(scale(tick), 338, f"{tick:,}".replace("-", "−"), 16, muted, "middle")
    for y, role, result, color in [(168, "개발", dev, "#45647d"), (258, "검증", test, teal)]:
        sample = result["rq2"]
        first = int(result["start"][:4]) + int(role == "검증")
        label(31, y-4, f'{role}   {sample["usable"]}주', 20, color, weight=700)
        label(31, y+21, f'{first}–{result["end"][:4]}년', 16, muted)
        lo, hi = [z * factor for z in sample["interval_bp"]]
        pt = sample["mean_bp"] * factor
        require(-560 < lo < pt < hi < 1610 and (lo < 0) == (role == "검증"), "Review axis scale or caption")
        line(scale(lo), y, scale(hi), y, color, 4)
        for v in (lo, hi):
            line(scale(v), y-10, scale(v), y+10, color, 3)
        out.append(f'<circle cx="{scale(pt):.1f}" cy="{y}" r="8" fill="{color}"/>')
        label(1087, y+7, f"{pt:,.0f}   [{lo:,.0f} ~ {hi:,.0f}]".replace("-", "−"), 20,
              color, "end", 700)
    line(30, 359, 1090, 359, "#c4d2db")
    label(30, 391, "단기국채 계정 손실 − 중기국채 계정 손실     |     0 오른쪽은 중기국채가, 왼쪽은 단기국채가 유리한 범위", 16, muted)
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate the report graphic")
    args = parser.parse_args()
    drawing = graph(*read_both())
    path = DOC / "07_comparison.svg"
    if args.write:
        path.write_text(drawing, encoding="utf-8", newline="\n")
    require(path.read_text(encoding="utf-8") == drawing, "Graphic differs from aggregate files")
    print("OK development and holdout exhibits | checked public aggregates only")
