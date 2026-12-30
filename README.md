# 원화 기준 글로벌 멀티에셋 포트폴리오의 방어자산과 리밸런싱

가상 국내 연기금 해외자산 100억 원을 대상으로 한 연구 · 2008~2025년 · Python

## 프로젝트 흐름부터 보기

**[처음부터 끝까지 데이터 흐름도 보기](docs/pension/00_Project_Flow.md)** — 원본 CSV, 전처리 파일, 분석 입력, 가설검정과 백테스트 결과, 최종 보고서까지 연결했다. 처음 보는 사람은 이 페이지부터 읽으면 된다.

연구과제 정의(01) → 선행연구(02) → 가설(03) → 데이터 준비(04) → 검정·매매 기준 고정(05) → 개발 분석(06) → 표본 외 검증(07) → 최종 보고서(08)

[![연구 전체 순서: 원본 데이터, 개발, 표본 외 검증, 결과 비교](docs/pension/00_flow_overview.svg)](docs/pension/00_Project_Flow.md)

[개발 CSV 상세 흐름](docs/pension/00_flow_development.svg) · [검증 CSV 상세 흐름](docs/pension/00_flow_holdout.svg)

## 처음 읽는 순서

| 목적 | 읽을 문서와 순서 |
|---|---|
| 처음 연구를 이해할 때 | **[전체 흐름도와 CSV 변환 예시](docs/pension/00_Project_Flow.md)** |
| 주요 결과만 확인 | **[최종 보고서](docs/pension/08_Committee.md)** (4쪽) → 아래 연구 요약 |
| 연구에 사용한 데이터 | **[데이터 출처와 다운로드](data/README.md)** → **[전체 데이터·컬럼 사전](data/DATA_DICTIONARY.md)** ([CSV](data/data_dictionary.csv)) → [05 분석 계획](docs/pension/05_Analysis_Plan.md) |
| 연구 내용을 공부 | [01 연구과제 정의](docs/pension/01_Pension_Research_Brief.md) → [03 가설](docs/pension/03_Pension_Hypotheses.md) → [데이터 설명](data/README.md) → [04-3 매매 규칙](docs/pension/04_3_Rebalancing.md) → [05 분석 계획](docs/pension/05_Analysis_Plan.md) → [06 개발 결과](docs/pension/06_Development.md) → [07 표본 외 검증](docs/pension/07_Holdout.md) |
| 직접 실행하고 검산 | [데이터 다운로드](data/README.md) → [입력 준비](docs/pension/04_Reproduction.md) → [개발 재현](docs/pension/06_Reproduction.md) → [검증 재현](docs/pension/07_Reproduction.md) → [보고서 검산](docs/pension/08_Reproduction.md) |

[인쇄용 4쪽](docs/pension/08_Committee.html) · [선행연구·데이터 점검 등 전체 문서 목록](docs/pension/README.md)

## 연구 요약

글로벌 주식이 급락한 39주 중 미국 중기국채 ETF가 원화로 수익을 낸 주는 32주였다. 그중 **9주에는 단기국채를 보유한 계정의 손실이 더 작았다.** 채권이 원화로 올랐다는 사실만으로는 만기를 늘리는 게 유리한지 알 수 없다.

가상 연기금의 해외자산 100억 원에서 주식과 금, 나머지 채권의 비중을 그대로 뒀다. 15억 원을 미국 중기국채에 넣은 경우와 같은 달러 금액을 단기국채에 넣은 경우를 매주 비교했다. 두 계정 모두 환헤지를 하지 않았다.

![급락 주 평균 원화 손실 감소액. 개발 구간 916만 원, 검증 구간 169만 원. 검증 구간의 95% 신뢰구간은 −473만 원에서 +812만 원이다.](docs/pension/07_comparison.svg)

개발 구간에서 정한 급락 기준을 검증 구간에 적용했다. 중기국채 편입으로 줄어든 손실은 검증 구간에서 주당 평균 169만 원이었다. 손실 증가 가능성도 남았고, 사전에 정한 최소 개선액 1천만 원은 95% 신뢰구간 상한을 넘었다. **급락기 방어를 위해 국채 만기를 늘릴 근거는 이번 검증에서 충분하지 않았다.**

## 운용 결정을 바꿀 만한 결과

| 운용 질문 | 2018~2025년 관측 결과 | 판단할 때 볼 항목 |
|---|---|---|
| 달러 강세와 중기국채 수익이 각각 얼마나 기여했나? | 급락 주 중기국채의 원화 수익률은 평균 +1.20%. 환율 기여 +0.99%p, 채권 기여 +0.21%p | 같은 달러 금액을 단기국채에 뒀을 때의 계정 손실 |
| 금은 평소 주식과 상관이 낮으니 급락기에 유리할까? | 평시 원화 상관은 0.105. 금 10%를 편입한 계정은 단기국채 대체안과 비교해 급락 주에 평균 567만 원 더 잃었다. | 금을 편입할 때 줄이는 자산과 위기 때의 동반 손실 |
| 주식 비중이 55~65% 밖에 있을 때만 복원하면? | 분기 복원과 비교해 거래일은 31일에서 3일로 줄었고, 범위 밖에 머문 날은 21일에서 64일로 늘었다. | 거래 규모와 비중 이탈을 허용하는 기간 |

### 수익률이 가장 높았던 규칙을 다음 기간에도 쓸 수 있을까?

편도 비용 5bp를 가정했다. 월말 종가로 주문을 결정하고 다음 미국 거래일 종가에 비중을 조정했다. 아래 연복리수익률은 원화 기준이며 누적 보유 경로에서 비용을 차감한 값이다.

| 복원 규칙 | 개발 연복리 | 검증 연복리 | 검증 최대낙폭 | 검증 연간 회전율 |
|---|---:|---:|---:|---:|
| 단순 보유 | 5.85% | 13.44% | 16.75% | 0.00% |
| 분기마다 전부 복원 | 6.40% | 13.20% | 16.32% | 7.13% |
| 55~65% 밖에서 전부 복원 | 6.52% | 13.48% | 16.75% | 2.39% |
| 55~65% 밖에서 절반 복원 | 6.74% | 13.40% | 16.75% | 1.60% |
| 55~63% 밖에서 전부 복원 | 6.50% | 13.22% | 16.75% | 2.96% |

개발 구간에서 수익률이 가장 높았던 절반 복원은 검증 구간에서도 거래 규모를 줄였다. 다만 전부 복원과의 연복리 차이는 연 −7.80bp였고 95% 참고 구간은 −28.10~+38.11bp였다. 연간 수익률 희생을 10bp 안으로 제한한다는 조건을 충족했는지 확정하기 어려웠다.

[주문 규칙과 거래 예시](docs/pension/04_3_Rebalancing.md) · [개발 성과 20개](docs/pension/06_policies.csv) · [검증 성과 20개](docs/pension/07_policies.csv) · [검증 통계](docs/pension/07_results.json)

### 비용을 아껴서 연복리가 높아졌을까?

검증 기간에 월말 밴드 전부 복원의 연복리수익률은 분기 복원 대비 27.76bp 높았다. **거래비용을 0으로 둬도 격차는 27.23bp였다.** 주문 시점이 달라지면서 어떤 비중으로 시장을 지나왔는지가 수익률 차이의 대부분을 설명했다.

2021년 4월에는 주식 비중이 21거래일 내내 65%를 넘었다. 월말에만 판단해 5월 3일에야 목표 비중으로 돌아왔다. [투자위원회 검토안](docs/pension/08_Committee.md)에서는 55~65%가 월말 주문 기준일 때에 한해 두 방식을 6개월간 모의 운용하는 절차를 제안했다.

## 분석 설계와 검증 범위

글로벌 주식 ACWI 60%, 미국 종합채권 AGG 10%, 중기국채 IEF 15%, 금 GLD 10%, 단기국채 BIL 5%로 출발했다. 손실 비교는 매주 같은 원금에서 시작했다. 리밸런싱 실험에서는 매일 보유량을 이월했다. 두 계산을 구분해야 주별 손실 감소액을 누적 운용수익으로 오해하지 않는다.

| 기간 | 용도 | 미국 거래일 | 예정 주 / 원화 비교 가능 | 예정 월 / 원화 비교 가능 |
|---|---|---:|---:|---:|
| 2008-03-31~2017-12-29 | 개발과 급락 경계 산출 | 2,458 | 508 / 496 | 117 / 115 |
| 2017-12-29 종가~2025-12-31 | 2018년 이후 검증 | 2,012 | 417 / 407 | 96 / 94 |

[분석 계획](docs/pension/05_Analysis_Plan.md)에 따라 개발 구간에서 ACWI 달러 주간 수익률의 하위 10% 경계(약 −2.5594%)를 구했다. [저장한 값](docs/pension/06_calibration.json)을 검증 구간에 적용했다. 평균 손실 차이가 0이라는 주 가설의 양측 p값은 개발 0.0061, 검증 0.5798이었다. 이 값만으로 기간 간 차이가 유의하다고 해석할 수 없다.

실제 ETF 수정종가와 연준 H.10 원·달러 환율을 사용했다. 시세 이용 조건에 따라 ETF 원본과 개별 수익률, 거래 장부는 로컬에만 둔다. 공개 환율, 출처, 결측일, 코드, 집계 결과는 [데이터 명세](data/README.md)에서 확인할 수 있다.

## 저장소 구성

기본 브랜치(main)에는 이 연구의 문서와 실행 코드만 둔다.

| 위치 | 내용 |
|---|---|
| [docs/pension/](docs/pension/README.md) | 연구 정의부터 최종 보고서까지 1~8단계 |
| [data/](data/README.md) | 원본 출처, 사용 컬럼, 공개 환율 CSV, 평가일, 합성 예제, 실제 시세 다운로드 방법 |
| [pension_data.py](pension_data.py) · [pension_data_audit.py](pension_data_audit.py) | 자료 확보 및 일별·주별·월별 입력 검증 |
| [pension_protocol.py](pension_protocol.py) · [pension_rebalance.py](pension_rebalance.py) | 주 검정, 매매 규칙 및 시뮬레이션 |
| [pension_development.py](pension_development.py) · [pension_holdout.py](pension_holdout.py) | 개발과 표본 외 분석 실행 |
| [pension_committee.py](pension_committee.py) · [pension_print.py](pension_print.py) | 최종 보고서의 검산과 인쇄용 문서 생성 |
| [tests/](tests/) | 최종 연구의 단위·통합 테스트 |

## 처음 실행하기

Python 3.12를 사용한다. 설치 후 공개 환율, 합성 ETF 및 공개 집계표로 아래 점검을 실행할 수 있다. 별도의 회원가입이나 API 키는 필요 없다.

### 1. 저장소 받기

Git이 있으면 터미널에서 아래 두 줄을 실행한다. Git이 없으면 [ZIP 다운로드](https://github.com/Bang98-lab/macro-regime-asset-allocation/archive/refs/heads/main.zip) 후 압축을 풀고 `README.md`와 `requirements.txt`가 같이 보이는 폴더에서 터미널을 연다. ZIP 사용자는 2번으로 넘어간다.

```bash
git clone https://github.com/Bang98-lab/macro-regime-asset-allocation.git
cd macro-regime-asset-allocation
```

### 2. 내 운영체제에 맞는 블록 하나만 실행하기

**Windows PowerShell** 에서는 다음 명령을 위에서부터 한 줄씩 실행한다. 별도로 가상환경을 활성화할 필요가 없다.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe pension_data.py verify
.\.venv\Scripts\python.exe pension_data.py demo
.\.venv\Scripts\python.exe pension_evaluation.py
.\.venv\Scripts\python.exe pension_holdout.py verify
.\.venv\Scripts\python.exe pension_comparison.py
.\.venv\Scripts\python.exe pension_committee.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**macOS 또는 Linux** 에서는 다음 명령을 실행한다.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python pension_data.py verify
.venv/bin/python pension_data.py demo
.venv/bin/python pension_evaluation.py
.venv/bin/python pension_holdout.py verify
.venv/bin/python pension_comparison.py
.venv/bin/python pension_committee.py
.venv/bin/python -m unittest discover -s tests -v
```

### 3. 성공 여부 확인하기

```text
OK verify | sessions=2458 | same_date_fx=2435 | weekly_pairs=496 | monthly_pairs=115
OK demo | rows=2458 | synthetic_etf=True | data/local/step04/demo/panel.csv
OK protocol 1.0 | synthetic only | policies=5 | costs=4
OK holdout inputs | sessions=2012 | krw_marks=1989
OK development and holdout exhibits | checked public aggregates only
OK committee diagnostics | public tables only
```

테스트 요약에서 `OK`를 확인한다. 생성된 `data/local/step04/demo/panel.csv`를 열면 날짜별 ETF 5종목과 원·달러 환율을 한 줄에서 볼 수 있다. **데모의 ETF 가격은 합성값이고 환율은 실제 관측값이다.** 이 파일로 투자 성과를 해석하면 안 된다.

[GitHub 자동 테스트](https://github.com/Bang98-lab/macro-regime-asset-allocation/actions/workflows/reproduce-data.yml)에서는 공개 자료와 합성 예제로 검산한다. 실제 ETF 시세로 다시 계산할 때는 아래 안내를 따른다.

### 4. 실제 자료로 다시 계산하기

| 목적 | 읽을 문서 | 실행 코드 |
|---|---|---|
| 2018~2025년 검증 결과 재현 | [검증용 시세 받기와 실행 순서](docs/pension/07_Reproduction.md) | [검증 분석](pension_holdout.py) |
| 개발 경계부터 직접 계산 | [개발 자료 확보](docs/pension/04_Reproduction.md) → [개발 결과 재현](docs/pension/06_Reproduction.md) | [개발 분석](pension_development.py) |
| 거래비용과 연속 이탈 기간 확인 | [공개 집계와 장부 검산](docs/pension/08_Reproduction.md) | [추가 계산](pension_committee.py) · [보고서 출력](pension_print.py) |
| 계산과 그래프 검산 | [검정 설계](docs/pension/05_Analysis_Plan.md) | [독립 계산](pension_crosscheck.py) · [그래프 생성](pension_comparison.py) |

검증 보고서만 재현하려면 개발 가격을 다시 받을 필요가 없다. 새로 받은 가격이 기존 해시와 다르면 별도 실행으로 저장한다. 같은 시세로 계산한 재현 결과와 가격이 개정된 뒤의 결과를 구분하기 위해서다.

## 이전 연구 기록

거시경제 국면별 자산배분 및 원화 월간 예비분석, 환헤지 설계 초안은 [archive/previous-research](https://github.com/Bang98-lab/macro-regime-asset-allocation/tree/archive/previous-research) 브랜치에서 확인할 수 있다. 이 연구를 실행하는 데 보관 브랜치는 필요하지 않다.

[현재 연구 문서](docs/README.md) · [연구 질문과 가설](docs/pension/03_Pension_Hypotheses.md) · [코드 라이선스](LICENSE)
