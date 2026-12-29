"""Rebuild the Step 6 graphic from public aggregates. No private market inputs."""
import argparse
import csv
import json
from math import isclose, isfinite
from pathlib import Path

DOC = Path(__file__).resolve().parent / "docs" / "pension"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_public():
    def read(name):
        return json.loads((DOC / name).read_text(encoding="utf-8"))

    config, cal, r = map(read, ("05_protocol.json", "06_calibration.json", "06_results.json"))
    with (DOC / "06_policies.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    dev, policy = config["development"], config["rebalance"]
    for key in ("start", "end", "plan_commit", "protocol", "sample", "prices_sha256",
                "fx_sha256", "sessions_sha256"):
        check(cal[key] == r[key], "Source mismatch: " + key)
    check(r["sample"] == "development" and r["protocol"] == config["version"] and
          r["sessions_sha256"] == dev["session_file_sha256"], "Unexpected sample")
    check(cal["windows"]["usd_week"]["n"] == dev["weekly_pairs_before_fx_filter"] and
          cal["cutoffs"]["usd_week_05"] < cal["cutoffs"]["usd_week_10"] <
          cal["cutoffs"]["usd_week_15"] < 0, "Inconsistent calibration")
    a, b, c = r["rq1"], r["rq2"], r["rq3"]
    check(isclose(a["bond_pp"] + a["fx_pp"] + a["interaction_pp"], a["total_pp"]),
          "Currency attribution mismatch")
    check(isclose(b["loss_bill_bp"] - b["loss_ief_bp"], b["mean_bp"]) and
          b["usable"] == b["lower_loss"] + b["higher_loss"] + b["zeros"] and
          b["stress_total"] == b["usable"] + r["coverage"]["stress_missing"],
          "Loss or count mismatch")
    check(b["material"] == (b["interval_bp"][0] > config["primary"]["material_reduction_bp"]),
          "Materiality flag mismatch")
    pairs = {(int(row["cost_bp"]), row["policy"]) for row in rows}
    check(pairs == {(bp, name) for bp in policy["cost_grid_bp"] for name in policy["policies"]}
          and len(rows) == len(pairs) == c["scenarios"], "Policy grid mismatch")
    for row in rows:
        check(int(row["valid_months"]) == dev["monthly_pairs_after_fx_filter"] and
              all(isfinite(float(v)) for k, v in row.items() if k != "policy"), "Invalid policy row")
    base = {x["policy"]: x for x in rows if int(x["cost_bp"]) == policy["base_cost_bp"]}
    for key, column, lhs in (("growth_delta", "cagr", "partial"), ("es_delta", "es90", "quarter")):
        check(isclose(float(base[lhs][column]) - float(base["band"][column]),
                      c["intervals"][key]["estimate"], abs_tol=2e-12), "Contrast mismatch")
    return config, r


def svg(config, result):
    """Forest plot in ten-thousand KRW per 10 billion, on one common linear axis."""
    main = result["rq2"]
    rule = config["primary"]
    to_units = config["reference_krw"] / 1e8
    value = main["mean_bp"] * to_units
    limit = rule["material_reduction_bp"] * to_units
    x = lambda amount: 182 + amount * .395
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 390" role="img" '
             'aria-labelledby="title desc" lang="ko">',
             '<title id="title">급락 주 평균 원화 손실 감소액과 95% 신뢰구간</title>',
             '<desc id="desc">단기국채 대체안의 손실에서 중기국채 편입안의 손실을 뺀 값. '
             '세 구간 모두 0을 넘지만 최소 개선액 1천만 원을 포함한다.</desc>',
             '<rect width="1080" height="390" rx="14" fill="#f7fafb"/>',
             '<g font-family="Noto Sans CJK KR, Malgun Gothic, Apple SD Gothic Neo, sans-serif">']

    def label(left, top, text, size=18, color="#17344d", anchor="start", bold=400):
        parts.append(f'<text x="{left:g}" y="{top}" font-size="{size}" font-weight="{bold}" '
                     f'fill="{color}" text-anchor="{anchor}">{text}</text>')

    def line(x0, y0, x1, y1, color, width=1, dashed=False):
        style = ' stroke-dasharray="6 5"' if dashed else ''
        parts.append(f'<line x1="{x0:.1f}" x2="{x1:.1f}" y1="{y0}" y2="{y1}" '
                     f'stroke="{color}" stroke-width="{width}"{style}/>')

    label(32, 45, "급락 주에 중기국채가 줄인 평균 원화 손실", 26, bold=700)
    label(1044, 43, f'개발 표본  ·  {main["usable"]}주  ·  100억 원 계정', 17, "#496174", "end")
    line(32, 68, 1046, 68, "#cfdce1")
    label(33, 106, "블록 길이", 16, "#496174")
    label(x(0), 106, "차이 없음", 16, "#496174", "middle")
    label(x(limit), 106, "최소 개선액  1,000", 16, "#99500e", "middle", 700)
    label(1044, 106, "평균  [95% 구간]  ·  만 원", 16, "#496174", "end")
    parts.append('<rect x="20" y="128" width="1040" height="60" rx="6" fill="#e2f3ef"/>')
    for tick in (0, 500, 1000, 1500):
        line(x(tick), 117, x(tick), 318, "#b56a20" if tick == limit else "#95aab4",
             2 if tick == limit else 1, tick != 0)
        label(x(tick), 346, f"{tick:,}", 16, "#496174", "middle")
    intervals = [(rule["block_weeks"], main["interval_bp"])]
    for length in rule["alternative_blocks"]:
        intervals.append((length, result["sensitivity"]["block_weeks"][str(length)]["interval_bp"]))
    for pos, (length, bounds) in enumerate(intervals):
        y, color = 158 + pos * 64, "#00675d" if pos == 0 else "#385a76"
        low, high = [z * to_units for z in bounds]
        check(0 < low < value < limit < high <= 1600, "Review chart scale and description")
        label(33, y+7, f"{length}주" + ("  기본" if pos == 0 else ""), 19, color, bold=700)
        line(x(low), y, x(high), y, color, 4)
        for cap in (low, high):
            line(x(cap), y-9, x(cap), y+9, color, 3)
        parts.append(f'<circle cx="{x(value):.1f}" cy="{y}" r="8" fill="{color}"/>')
        label(1044, y+7, f"{value:,.0f}  [{low:,.0f} ~ {high:,.0f}]", 19, color, "end", 700)
    label(32, 378, "단기국채 대체안 손실 − 중기국채 편입안 손실    |    점은 평균, 선은 블록 재표집 95% 신뢰구간", 15, "#496174")
    return "\n".join(parts + ["</g></svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate the SVG from checked aggregates")
    args = parser.parse_args()
    graph = svg(*read_public())
    output = DOC / "06_loss.svg"
    if args.write:
        output.write_text(graph, encoding="utf-8", newline="\n")
    check(output.read_text(encoding="utf-8") == graph, "Graphic differs from published aggregates")
    print("OK development exhibit | public aggregates only")
