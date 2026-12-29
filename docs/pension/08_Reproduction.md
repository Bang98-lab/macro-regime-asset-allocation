# 투자위원회 검토안 읽기와 검산

[보고서 본문](08_Committee.md) · [인쇄용 HTML](08_Committee.html) · [검증 보고서](07_Holdout.md) · [저장소 처음으로](../../README.md)

보고서만 읽으려면 본문을 열면 된다. 출력하려면 인쇄용 HTML을 연 뒤 GitHub 파일 화면 오른쪽 위에서 **Download raw file**을 선택한다. 내려받은 파일을 브라우저로 열고 인쇄 창에서 A4, 배율 100%, 여백 없음, 배경 그래픽 켜기, 머리글과 바닥글 끄기를 선택한다. 한글 글꼴에 따라 줄바꿈이 달라지면 미리보기에서 네 쪽이 되도록 배율을 조정한다.

## 1. 공개 집계표로 확인할 수 있는 항목

[설치 안내](../../README.md)에 따라 Python 3.12와 패키지를 준비하고 저장소 최상위에서 실행한다. 검산에는 Pandoc이나 새 ETF 시세가 필요 없다.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe pension_comparison.py
.\.venv\Scripts\python.exe pension_committee.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_pension_committee.py" -v
```

**macOS 또는 Linux**

```bash
.venv/bin/python pension_comparison.py
.venv/bin/python pension_committee.py
.venv/bin/python -m unittest discover -s tests -p "test_pension_committee.py" -v
```

첫 명령은 [개발 결과](06_results.json)와 [검증 결과](07_results.json)를 점검한다. 두 번째 명령은 [개발 정책표](06_policies.csv)와 [검증 정책표](07_policies.csv)에서 비용별 격차를 다시 계산한다. 이탈일 합계와 연속 기간에 모순이 없는지 보고 [그래프](08_trading.svg)를 대조한다. 출력은 다음과 같다.

```text
OK development and holdout exhibits | checked public aggregates only
OK committee diagnostics | public tables only
```

세 번째 명령은 [테스트](../../tests/test_pension_committee.py)를 실행한다. 결측 비중, 중복 날짜, 주말을 사이에 둔 연속 거래일, 경계값, 격차의 부호 등을 확인한 뒤 OK가 나오면 된다.

## 2. 보고서의 0.53bp가 나온 계산

원화 연복리수익률은 CSV의 cagr 열에 소수로 기록했다. 같은 비용에서 월말 밴드 전부 복원(band)과 분기 복원(quarter)의 차이에 10,000을 곱하면 연간 bp가 된다.

| 편도 비용 | 개발 구간 격차 | 검증 구간 격차 | 검증 구간에서 비용 0bp 대비 격차 변화 |
|---|---:|---:|---:|
| 0bp | 11.93bp | 27.23bp | 0.00bp |
| 5bp | 12.27bp | 27.76bp | 0.53bp |
| 10bp | 12.61bp | 28.30bp | 1.07bp |
| 25bp | 13.62bp | 29.90bp | 2.67bp |

편도 5bp에서 격차는 27.76021666bp, 비용이 없을 때는 27.22538116bp다. 두 값의 차이는 0.53483550bp다. 비용을 바꿨을 때 복리 성과 차이가 얼마나 달라지는지 보여준다. 실제로 지출한 수수료의 원화 합계와는 단위가 다르다. 표에 표시한 수익률은 반올림했으므로 검산할 때는 CSV의 값을 쓴다.

## 3. 일별 장부가 있어야 확인할 수 있는 항목

[개발 분석](06_Reproduction.md)과 [검증 분석](07_Reproduction.md)에서 원본 해시가 일치하는 자료로 각각 실행해야 한다. 다음 두 파일이 있어야 연속 이탈 기간을 처음부터 다시 셀 수 있다.

- `data/local/step06/development-4427c2b3f67e/ledger_base.csv`
- `data/local/step07/holdout-5c385c39f333/ledger_base.csv`

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe pension_committee.py --ledgers
```

**macOS 또는 Linux**

```bash
.venv/bin/python pension_committee.py --ledgers
```

성공하면 `OK committee diagnostics | daily ledgers`가 나온다. 원본 해시가 달라 대체 경로로 실행했다면 폴더 이름을 바꿔 끼우지 않는다. 수정종가가 바뀌면 비중과 주문일이 달라질 수 있다.

[검산 코드](../../pension_committee.py)는 뉴욕증권거래소 거래일을 대조하고 매매일 수와 편도 5bp 비용을 확인한다. 매일 주문 처리 후 종가 비중이 55% 미만 또는 65% 초과인 날을 센다. 경계에 닿으면 범위 안이다. 휴장일은 연속성을 끊지 않는다. 모든 정책을 같은 55~65%로 평가하므로 비대칭 정책의 주문 기준(55~63%)과 구별한다.

[추가 집계](08_diagnostics.json)에서 06은 개발, 07은 검증이다. days는 이탈일 합계, runs는 이탈 구간 수, longest는 최장 거래일 수다. first와 last는 가장 긴 구간의 시작과 끝이다. 길이가 같으면 먼저 발생한 구간을 적었다. 검증 기간의 월말 밴드는 9차례에 걸쳐 총 64거래일을 벗어났다. 2021년 4월의 21거래일이 최장이었고, 5월 3일에 60%로 복원했다.

비용별 격차와 연속 이탈 기간은 기존 분석을 해석하기 위해 덧붙인 기술통계다. [사전 계획](05_Analysis_Plan.md)의 주 검정과 채택 기준은 그대로 뒀다. 6개월 모의 운용은 위원회에 제안한 절차이며 실제 운용 결과는 없다.

## 4. 인쇄용 문서 다시 만들기

본문이나 그래프를 바꿀 때만 이 단계가 필요하다. [Pandoc](https://pandoc.org/installing.html)을 설치한 뒤 `pandoc --version`으로 실행 여부를 확인한다. 제작 환경에서는 Pandoc 3.1.11.1과 Noto Sans CJK KR을 사용했다.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe pension_print.py
```

```bash
# macOS 또는 Linux
.venv/bin/python pension_print.py
```

[출력 코드](../../pension_print.py)가 보고서 본문과 두 그래프, [인쇄 서식](08_print.css)을 합친다. 결과는 `data/local/step08/KRW_Investment_Committee.html`이다. 인쇄용 HTML에는 이미지와 서식이 포함돼 있어 내려받은 뒤에는 인터넷 연결 없이 읽을 수 있다.

공개 집계와 그림을 갱신할 때만 `pension_committee.py --ledgers --write`를 사용한다. 이 명령은 집계 JSON과 거래일 그래프를 덮어쓴다. 그 뒤 본문의 숫자를 대조하고 인쇄본을 다시 만들어 네 쪽을 확인한 다음 저장소의 HTML을 교체한다.
