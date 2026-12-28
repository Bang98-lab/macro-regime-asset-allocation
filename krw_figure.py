"""Render a compact SVG from the two stress definitions, without font dependencies."""
import csv
import sys
from pathlib import Path


def draw(path):
    with path.open(encoding="utf-8") as f:
        data = [r for r in csv.DictReader(f) if r["start"] == "2008-04" and r["pct"] == "10"]
    if [r["currency"] for r in data] != ["USD", "KRW"]:
        raise ValueError("Missing comparison")
    ink, muted = "#142E46", "#47637A"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 422" role="img">',
           '<title>주식 급락월의 미국 중기 국채 원화 수익 기여도</title>',
           '<rect width="960" height="422" rx="16" fill="#f4f8fb"/>',
           '<g font-family="Noto Sans CJK KR, Malgun Gothic, sans-serif">']

    def label(x, y, s, size=17, color=ink, bold=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{bold}" text-anchor="{anchor}">{s}</text>')

    label(34, 44, "주식 급락월의 미국 중기 국채 수익 분해", 25, ink, 700)
    label(34, 76, "ACWI 월 수익률 하위 10%  ·  IEF 월평균 기여도(%p)  ·  2008.04–2017.12", 16, muted)
    label(878, 114, "원화 수익률", 16, muted, 400, "middle")
    scale = 445 / max(1., max(abs(100*float(r[k])) for r in data for k in ("bond", "fx")))
    x0 = 302
    for i, row in enumerate(data):
        y = 158 + 111*i
        label(34, y+6, row["currency"]+" 기준", 19, ink, 700)
        label(34, y+37, row["months"]+"개월", 16, muted)
        label(878, y+23, f'{100*float(row["total"]):+.2f}%', 23, ink, 700, "middle")
        for j, (key, name, color) in enumerate([("bond", "국채", "#255F97"),
                                                ("fx", "환율", "#00796B")]):
            cy = y + 35*j
            value = 100*float(row[key])
            x = x0+scale*value
            label(163, cy+6, name, 17, muted)
            svg.append(f'<rect x="{min(x,x0):.2f}" y="{cy-11}" width="{abs(x-x0):.2f}" '
                       f'height="22" rx="3" fill="{color}"/>')
            label(x+8 if value >= 0 else x-8, cy+6, f"{value:+.2f}", 17, color, 700,
                  "start" if value >= 0 else "end")
    svg.append(f'<path d="M{x0} 126 V330 M34 230 H926 M34 345 H926" stroke="#b4c7d5"/>')
    label(x0, 115, "0", 15, muted, 400, "middle")
    label(34, 377, f'두 기준에 공통으로 포함된 달은 {data[1]["overlap"]}개월이다.', 17, ink, 700)
    terms = [f'{100*float(r["interaction"]):+.2f}%p' for r in data]
    label(34, 402, f'원화 수익률에는 국채와 환율의 교차항(위 {terms[0]}, 아래 {terms[1]})도 포함했다.', 15, muted)
    return "\n".join(svg+["</g></svg>"])+"\n"


if __name__ == "__main__":
    path = (Path(sys.argv[1]) if len(sys.argv) > 1 else
            sorted(Path("data/local").glob("*/krw_study/sensitivity.csv"))[-1])
    output = path.with_name("krw_stress.svg")
    output.write_text(draw(path), encoding="utf-8")
    print(output)
