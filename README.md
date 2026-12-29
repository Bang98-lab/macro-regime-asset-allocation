# 한국 기관투자자의 글로벌 멀티에셋 위험관리

**주식 급락기에 원화 손실을 줄인 건 미국 국채였을까, 달러였을까?** 가상 연기금의 해외자산 계정에서 두 효과를 구분하고, 주식 비중이 목표에서 벗어났을 때 방어자산을 얼마나 팔아야 할지 검토한다.

[연구 설계](docs/pension/README.md) · [가설과 검정](docs/pension/03_Pension_Hypotheses.md) · [분석 계획 v1.0](docs/pension/05_Analysis_Plan.md) · [리밸런싱 규칙](docs/pension/04_3_Rebalancing.md) · [데이터 명세](data/README.md) · [실행 안내](docs/pension/04_Reproduction.md)

> **6단계 · 개발 구간 분석**　[개발 결과 보고서](docs/pension/06_Development.md) ·　[실행 순서와 결과 해석](docs/pension/06_Reproduction.md) · [분석 코드](pension_development.py) · [독립 검산](pension_crosscheck.py)
>
> 실제 ETF 자료로 개발 분석을 실행하면 세 질문의 결과와 매매 장부가 개인의 `data/local/step06/`에 생성된다. 개발 구간에서 정한 [급락 기준](docs/pension/06_calibration.json)을 2018~2025년 검증에 그대로 적용한다.

## 세 가지 운용 질문

| 질문 | 비교 방법 | 판단 기준 |
|---|---|---|
| 1. 국채인가, 달러인가? | 미국 중기국채 ETF의 원화 수익률을 달러 총수익률, 환율 변화율, 두 값의 곱으로 분해 | 같은 급락 기간에 각 항목이 원화 수익에 기여한 크기 |
| 2. 평소 분산 효과가 위기에도 유지되는가? | 미국 중기국채를 같은 달러 금액의 단기국채로 교체해 같은 날짜에 비교 | 평시 변동성과 급락기 원화 손실 감소액 |
| 3. 주식 비중을 언제, 얼마나 복원할까? | 같은 초기 비중에서 출발한 다섯 정책의 보유량을 거래일마다 이월 | 원화 꼬리손실, 장기 수익률, 회전율과 목표 비중 이탈 |

**주 검정은 두 번째 질문이다.** 원화 기준으로 원금 아래로 내려간 금액을 손실로 정의한다. 100억 원 계정에서 단기국채 편입안이 4%, 중기국채 편입안이 3% 하락했다면 줄어든 손실은 1억 원이다. 두 계정 모두 이익이면 손실 감소액은 0원이다. 이 예시는 지표의 계산 방법을 보여준다.

## 손실 차이를 가려낼 수 있을까?

개발 구간의 글로벌 주식 달러 주간 수익률에서 하위 10% 경계를 한 번 구한다. 검증 구간에는 같은 경계를 적용한다. 급락 주의 중기국채 보유 효과를 100억 원 계정의 원화 손실 감소액으로 측정한다. 유효 급락이 20주 미만이거나 사건이 10개 미만이면 검정을 보류한다.

**합성 자료로 확인한 한계**　평균 손실 차이를 1천만 원으로 설정한 실험에서 차이가 없다는 가설을 기각한 비율은 기본 조건 69.1%, 급락 집중 조건 55.1%였다. 각 1,000회에 판정 보류를 포함했다. 실제 국채 성과를 의미하지 않는다. 기각에 실패하면 신뢰구간에 어느 정도의 손실 증가와 감소가 포함되는지 보고한다.

[검정과 판정 기준](docs/pension/05_Analysis_Plan.md) · [분석 설정](docs/pension/05_protocol.json) · [합성 실험 결과](docs/pension/05_power.json) · [검정 코드](pension_protocol.py)

## 비중이 60%에서 50%로 떨어진다면

초기 비중은 글로벌 주식 ACWI 60%, 미국 종합채권 AGG 10%, 미국 중기국채 IEF 15%, 금 GLD 10%, 미국 단기국채 BIL 5%로 설정했다. 환헤지는 하지 않는다.

분기말이 아닌 월말에 주식 비중이 50%가 됐다고 가정하자. **단순 보유**와 **분기 정기 복원**은 이날 주문하지 않는다. 아래 세 정책은 월말 종가로 목표를 정하고 다음 미국 거래일 종가에 조정한다고 가정한다.

![허용범위와 비대칭 정책은 50%에서 60%로, 부분 복원은 55%로 조정한다. 범위 안에서는 주문하지 않는다.](docs/pension/rebalancing.svg)

주식 비중이 64%라면 결과가 달라진다. 상한이 63%인 비대칭 정책만 주식을 매도한다. 기준값과 비용률은 가상 실험 조건이다. [주문·비용 코드](pension_rebalance.py)와 [합성 자료 테스트](tests/test_pension_rebalance.py)에서 규칙을 확인할 수 있다.

## 개발 자료와 검증 범위

2008-03-31부터 2017-12-29까지 같은 ETF 수정종가와 원·달러 현물환율을 두 가지 용도로 나눠 사용한다.

| 사용처 | 입력 자료 | 확인한 범위 |
|---|---|---|
| [급락 경계 산출](docs/pension/05_Analysis_Plan.md) | 전체 거래일의 `sessions.csv` | 환율 결측을 제외하기 전 달러 기준 508주 |
| [국채·달러 기여와 손실 비교](docs/pension/04_2_Inputs.md) | `daily.csv`, `weekly_pairs.csv`, `monthly_pairs.csv` | 같은 날 환율이 있는 2,435일과 연속 평가일 496주·115개월 쌍 |
| [리밸런싱 정책](docs/pension/04_3_Rebalancing.md) | `sessions.csv`, [판단일과 다음 거래일](docs/pension/04_3_calendar.csv) | 미국 거래일 2,458일, 월말 점검 116회 중 분기말 38회 |

환율이 빠진 23일에도 달러로 표시한 보유 자산과 주식 비중은 유지한다. 해당일의 원화 평가액은 비워 둔다. 월말 점검 횟수와 실제 매매 횟수는 다를 수 있다.

**후속 검증 계획**　2017-12-29 종가를 기준점으로 2018~2025년의 주간 417개, 월간 96개 구간을 별도로 평가한다. 이 수는 예정된 구간 수다. 해당 기간의 실제 시세와 유효 표본은 아직 확인하지 않았다.

[검증 기록](docs/pension/04_3_checks.json) · [공개 환율](data/raw/) · [평가일 표](data/processed/endpoints.csv) · [입력 생성 코드](pension_data.py)

## 처음 실행하기

Python 3.12를 사용한다. 설치 후 공개 환율과 합성 ETF로 아래 점검을 실행할 수 있다. 별도의 회원가입이나 API 키는 필요 없다.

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
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**macOS 또는 Linux** 에서는 다음 명령을 실행한다.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python pension_data.py verify
.venv/bin/python pension_data.py demo
.venv/bin/python pension_evaluation.py
.venv/bin/python -m unittest discover -s tests -v
```

### 3. 성공 여부 확인하기

```text
OK verify | sessions=2458 | same_date_fx=2435 | weekly_pairs=496 | monthly_pairs=115
OK demo | rows=2458 | synthetic_etf=True | data/local/step04/demo/panel.csv
OK protocol 1.0 | synthetic only | policies=5 | costs=4
```

테스트 요약에서 `OK`를 확인한다. 생성된 `data/local/step04/demo/panel.csv`를 열면 날짜별 ETF 5종목과 원·달러 환율을 한 줄에서 볼 수 있다. **데모의 ETF 가격은 합성값이고 환율은 실제 관측값이다.** 이 파일로 투자 성과를 해석하면 안 된다.

[합성 실험을 처음부터 다시 계산하는 방법](docs/pension/05_Analysis_Plan.md#7-직접-확인하는-순서)도 제공한다. 여기까지는 ETF 원자료가 필요 없다. 다음 두 단계는 개발용 시세를 준비하려는 경우에만 실행한다.

[GitHub Actions 실행 기록](https://github.com/Bang98-lab/macro-regime-asset-allocation/actions/workflows/reproduce-data.yml)에서 운영체제별 점검 상태를 확인할 수 있다. [자동 점검 설정](.github/workflows/reproduce-data.yml)은 공개 자료와 합성 예제만 사용한다. 실제 가격을 다루는 절차는 아래에서 별도로 선택한다.

### 4. 실제 ETF 입력이 필요한 경우

[자료 이용 조건](data/README.md)을 확인한 뒤 진행한다. 이미 `download-`로 시작하는 원본 폴더가 있다면 [보유 자료 재사용](docs/pension/04_Reproduction.md) 절차를 따른다. 처음 받는 경우 아래 명령으로 ETF 가격과 질문 1·2의 입력을 만든다.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe pension_data.py inputs
```

```bash
# macOS 또는 Linux
.venv/bin/python pension_data.py inputs
```

### 5. 같은 원본으로 리밸런싱 입력 만들기

`OK download` 줄에서 마지막 `/panel.csv`를 제외한 폴더 경로를 복사한다. 아래 명령 끝의 예시 경로를 그 경로로 바꾼다. `OK inputs`의 경로는 여기에 사용하지 않는다.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe pension_data.py rebalance data/local/step04/download-4427c2b3f67e
```

```bash
# macOS 또는 Linux
.venv/bin/python pension_data.py rebalance data/local/step04/download-4427c2b3f67e
```

정상 실행 시 `OK rebalance | sessions=2458 | reviews=116 | quarterly=38`과 저장 경로가 나온다. 실제 ETF 가격과 출력은 `data/local/`에만 저장한다. 외부 제공처의 응답이나 과거 수정가격은 시점에 따라 달라질 수 있다.

### 6. 개발 구간 분석 실행하기

위의 원본 폴더를 [6단계 재현 안내](docs/pension/06_Reproduction.md)에 따라 사용한다. 원본 식별자가 다르면 별도 버전으로 관리한다. 공개된 [집계 결과](docs/pension/06_results.json)와 [정책별 성과](docs/pension/06_policies.csv)를 대조할 수 있다. 일별 장부와 날짜별 수익률은 로컬에만 둔다.

[오류 해결 및 오프라인 실행](docs/pension/04_Reproduction.md) · [설계 변경과 이전 연구](docs/README.md) · [코드 라이선스](LICENSE)
