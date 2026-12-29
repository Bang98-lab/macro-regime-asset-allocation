"""Typeset the Korean committee memo as a self-contained A4 HTML file using Pandoc."""
from pathlib import Path
import re
import subprocess
import shutil

ROOT = Path(__file__).resolve().parent
DOC = ROOT / "docs" / "pension"
TARGET = ROOT / "data" / "local" / "step08" / "KRW_Investment_Committee.html"
URL = "https://github.com/Bang98-lab/macro-regime-asset-allocation/blob/main/docs/pension/"
SECTIONS = ("심의 안건", "급락기 손실", "리밸런싱", "실행 조건")


def typeset():
    exe = shutil.which("pandoc")
    if not exe:
        raise SystemExit("Install Pandoc for the optional A4 export.")
    source = (DOC / "08_Committee.md").read_bytes()
    body = subprocess.run([exe, "-f", "gfm", "-t", "html5", "--wrap=none"],
                          input=source, capture_output=True, check=True).stdout.decode()
    for key in ["07_comparison.svg", "08_trading.svg"]:
        svg = (DOC / key).read_text(encoding="utf-8")
        body, n = re.subn(r'<p><img src="' + re.escape(key) + r'" [^>]+/></p>',
                          lambda _: '<figure>' + svg + '</figure>', body)
        if n != 1:
            raise ValueError("Check embedded chart " + key)
    body = re.sub(r'href="([\w.]+)"', lambda m: 'href="' + URL + m[1] + '"', body)
    pages = re.split(r'(?=<h2[ >])', body)
    if len(pages) != len(SECTIONS):
        raise ValueError("Check page boundaries")
    css = (DOC / "08_print.css").read_text(encoding="utf-8")
    html = ['<!doctype html><html lang="ko"><head><meta charset="utf-8">',
            '<title>미국 국채의 만기와 주식 비중 조정 | 가상 연기금 투자위원회</title>',
            '<style>' + css + '</style></head><body>']
    for number, (heading, page) in enumerate(zip(SECTIONS, pages), 1):
        html += [f'<section class="s{number}">',
                 '<header><span>가상 연기금 &nbsp; / &nbsp; 투자위원회 검토안</span>'
                 f'<b>0{number} &nbsp; {heading}</b></header>',
                 '<main>' + page + '</main>',
                 '<footer><span>해외자산 운용 연구 &nbsp; · &nbsp; 원화 기준 &nbsp; / &nbsp; 2026. 12. 30.</span>'
                 f'<span>0{number} &nbsp; / &nbsp; 04</span></footer></section>']
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text("\n".join(html + ['</body></html>']), encoding="utf-8")
    print(TARGET)


if __name__ == "__main__":
    typeset()
