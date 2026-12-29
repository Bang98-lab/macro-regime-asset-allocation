# 한국 기관투자자의 글로벌 멀티에셋 위험관리

**주식이 급락했을 때 원화 손실을 줄인 건 미국 국채였을까, 달러였을까?** 가상 연기금이 주식 비중 60%를 목표로 운용하다 50%까지 내려갔다면, 방어자산을 팔아 곧바로 60%를 회복할지 55%까지만 조정할지도 검토한다.

**4단계 · 개발 자료 확인**　[무헤지 평가 자료](docs/pension/04_2_Inputs.md)와 [리밸런싱용 거래일 자료](docs/pension/04_3_Rebalancing.md)는 같은 ETF 5종과 현물환율에서 만들었다. 실제 시세로 입력 자료를 검증하고 합성 가격으로 주문·비용 규칙을 시험했다. 실제 백테스트 성과와 가설검정 결과는 아직 없다.

[연구 문서](docs/pension/) · [데이터와 변수 설명](data/README.md) · [상세 실행 안내와 오류 해결](docs/pension/04_Reproduction.md) · [분석 입력 생성 코드](pension_data.py)

## 처음 실행하는 순서

Python 3.12를 사용한다. 첫 설치에는 인터넷이 필요하다. 이후 아래 예제는 회원가입, API 키, 별도 시세 파일 없이 동작한다. 기존 연구의 스크립트를 미리 실행할 필요는 없다.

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
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**macOS 또는 Linux** 에서는 다음 명령을 실행한다.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python pension_data.py verify
.venv/bin/python pension_data.py demo
.venv/bin/python -m unittest discover -s tests -v
```

### 3. 성공 여부 확인하기

```text
OK verify | sessions=2458 | same_date_fx=2435 | weekly_pairs=496 | monthly_pairs=115
OK demo | rows=2458 | synthetic_etf=True | data/local/step04/demo/panel.csv
```

테스트 마지막 줄에 `OK`가 뜨면 된다. 생성된 `data/local/step04/demo/panel.csv`를 열면 날짜별 ETF 5종목과 원·달러 환율을 한 줄에서 볼 수 있다. **데모의 ETF 가격은 합성값이고 환율은 실제 관측값이다.** 이 파일로 투자 성과를 해석하면 안 된다.

[GitHub Actions 실행 기록](https://github.com/Bang98-lab/macro-regime-asset-allocation/actions/workflows/reproduce-data.yml)에서 운영체제별 점검 상태를 확인할 수 있다. [자동 점검 설정](.github/workflows/reproduce-data.yml)은 공개 자료와 합성 예제만 사용한다. 신규 시세 요청은 아래 4번에서 별도로 실행한다.

### 4. 실제 ETF와 환율로 무헤지 평가 자료 만들기

이용 권한이 있는 경우 아래 명령으로 2008년 3월 말~2017년 말의 ETF 수정종가를 새로 요청한다. 외부 제공처 상태에 따라 실패하거나 과거에 받은 값과 달라질 수 있다.

Windows PowerShell

```powershell
.\.venv\Scripts\python.exe pension_data.py inputs
```

macOS 또는 Linux

```bash
.venv/bin/python pension_data.py inputs
```

성공하면 `OK inputs`와 새 결과 경로가 표시된다. [파일별 사용법과 제외 기준](docs/pension/04_2_Inputs.md)을 확인한다. 이미 가격 CSV가 있으면 [보유 파일로 실행하는 방법](docs/pension/04_Reproduction.md)을 이용한다. 원본 두 개의 정확한 일치를 확인하는 `archive`는 별도의 선택 절차다.

### 5. 리밸런싱용 거래일 자료 준비하기

4번에서 출력된 `download-…` 폴더를 사용한다. 아래 경로는 이번 실행 예시로, 끝의 12자를 자신의 실행 결과에 맞춘다. 이미 다운로드한 폴더가 있으면 4번을 반복할 필요가 없다.

Windows PowerShell

```powershell
.\.venv\Scripts\python.exe pension_data.py rebalance data/local/step04/download-4427c2b3f67e
```

macOS 또는 Linux

```bash
.venv/bin/python pension_data.py rebalance data/local/step04/download-4427c2b3f67e
```

`OK rebalance | sessions=2458 | reviews=116 | quarterly=38`과 결과 경로를 확인한다. **RQ3에는 sessions.csv를 사용한다.** 4번의 daily.csv는 환율 결측일 23개가 빠져 있다. 실제 매매에는 그날의 ETF 가격도 필요하다.

## 연구 설계 · 2026.12.29

| 순서 | 문서 | 결정할 내용 |
|---|---|---|
| 01 | [연구과제 정의서](docs/pension/01_Pension_Research_Brief.md) | 위원회의 의사결정 범위와 세 질문 |
| 02 | [선행연구](docs/pension/02_Pension_Literature_Review.md) | 국내외 문헌과 연기금 사례에서 확인한 조건 |
| 03 | [가설 명세서](docs/pension/03_Pension_Hypotheses.md) | 주 가설, 손실액의 정의, 반대 결과와 기각 실패의 해석 |
| 04 | [데이터 점검](docs/pension/04_Pension_Data_Audit.md) | 미국 거래일과 환율 결측 처리 |
| 04-2 | [무헤지 평가 자료](docs/pension/04_2_Inputs.md) · [검증 기록](docs/pension/04_2_inputs.json) | 일별 관측값, 주간·월간 연속 평가일 쌍, 환헤지 자료 제외 근거 |
| 04-3 | [리밸런싱 정책과 입력](docs/pension/04_3_Rebalancing.md) · [일정](docs/pension/04_3_calendar.csv) · [검증 기록](docs/pension/04_3_checks.json) | 월말 판단, 다음 종가 체결과 비용 처리 |

**4단계 재현 자료**　[환율 원본](data/raw/) · [전처리 CSV](data/processed/) · [합성 ETF 예제](data/examples/synthetic_etf.csv) · [실행 안내](docs/pension/04_Reproduction.md)

**실제 전략 평가 전**　급락 판정과 검정력, 비용 가정, 비열등성 허용폭과 표본 외 검증 기간을 정한다. [운용 규칙 코드](pension_rebalance.py) · [검증 테스트](tests/test_pension_rebalance.py)

## 세 질문을 어떻게 검증할까?

1. **국채와 달러의 기여**　미국 국채의 원화 수익률을 달러 총수익률, 원/달러 환율 변화율, 두 값의 곱으로 나눈다. 각 항의 기여를 같은 급락 기간에 비교한다.
2. **평소의 분산과 급락기의 방어**　평소에는 계정 변동성을, 급락기에는 계정이 실제로 잃은 원화 금액을 비교한다. 주 검정은 무헤지 상태의 중기·단기 국채 비교 하나다. 금과 종합채권은 탐색 대상으로 둔다.
3. **리밸런싱 정책**　주식 목표 비중을 정기적으로 복원할 때와 허용범위를 벗어나야 거래할 때의 원화 손실·장기 수익률·회전율을 비교한다. 부분 복원, 단순 보유와 비대칭 규칙도 검토한다.

### 주 지표는 원화 손실 감소액이다

> **손실 감소액 = 단기 국채 편입안의 손실액 − 중기 국채 편입안의 손실액**  
> 각 안의 손실액은 원금 × max(−계정 수익률, 0)이다. 양수면 중기 국채를 보유해 손실이 줄었고, 음수면 손실이 늘었다.

예를 들어 원금 100억 원에서 두 안이 각각 −4%, −3%이면 중기안은 손실을 1억 원 줄인다. 각각 +1%, +2%이면 수익률 격차가 같아도 손실 감소액은 0원이다. 두 경우 모두 급락 조건을 충족했다면 표본에 포함한다. 이 수치는 계산 예시다.

## 개발 자료 점검 결과

[점검 코드](pension_data_audit.py) · [테스트](tests/test_pension_data_audit.py) · [검증 기록과 날짜 목록](docs/pension/04_coverage.json)

2008년 3월 31일~2017년 12월 31일에 ETF 다섯 종목의 미국 거래일 2,458개 중 2,435개에 같은 날짜의 환율이 있었다. 주간 평가일과 겹친 결측은 6일이다. 2018년 이후 시계열은 이번 점검에 사용하지 않았다.

| 기간 | 예정 평가일 | 예정일에 같은 날짜 환율이 있는 경우만 연결 | 기간 안의 마지막 공통일로 조정 |
|---|---:|---:|---:|
| 주간 | 509개 | 496개 구간 | 508개 구간 |
| 월간 | 118개 | 115개 구간 | 117개 구간 |

각 구간에는 시작·종료 평가일이 모두 필요하다. 중간에 빠진 날짜를 건너뛰어 연결하지 않는다. **구간 수는 수익률을 계산할 수 있는 횟수다.** 이 중 몇 번이 급락에 해당하는지, 실제로 어느 국채가 유리했는지는 아직 검정하지 않았다.

## 이전 연구 기록

2026-12-29에 RQ3을 환헤지 규모에서 리밸런싱 정책으로 바꿨다. 다음 자료는 변경 전 기록이며 현재 연구 설계는 위 표의 Markdown을 따른다.

[선물환 자료 조사](docs/pension/04_1_FX_Acquisition.md) · [요청표](docs/pension/04_FX_Request.csv) · [이전 문헌 PDF](docs/pension/02_Pension_Literature_Review.pdf) · [이전 가설 PDF](docs/pension/03_Pension_Hypotheses.pdf) · [이전 자료 점검 PDF](docs/pension/04_Pension_Data_Audit.pdf)


[월간 예비분석 보고서](docs/09_krw_findings.md) · [당시 가설](docs/08_krw_design.md) · [분석 코드](krw_study.py) · [전체 실행 순서와 결과표](https://github.com/Bang98-lab/macro-regime-asset-allocation/blob/8d06c619c28ad1fb6d6482037267ebb8b2e04f6f/README.md)

2008년 4월~2017년 12월의 117개월을 사용한 예비분석에서는 달러와 원화 기준으로 정한 주식 급락월이 각각 12개였고, 그중 5개만 겹쳤다. 새 설계에서는 두 운용안에 같은 날짜를 적용한다. 당시의 자산 비중과 가상 헤지 비용은 새 정책의 확정값으로 쓰지 않는다.

<details>
<summary>예비분석 그래프와 거시경제 연구 이력</summary>

![월간 예비분석에서 급락월 선정 기준에 따라 달라진 미국 국채와 달러의 기여](docs/krw_stress.svg)

이 저장소는 거시지표에 따른 전술적 자산배분 연구로 시작했다. 국면별 수익률의 유의한 차이를 찾지 못했고 주식·채권 상대수익률 예측은 학습 기간에 민감했다. 원화 환산 후 단기 국채의 변동성이 달라진 점에서 현재 연구 질문이 나왔다.

[초기 계획](docs/01_research_design.md) · [투자정책서](docs/02_investment_policy.md) · [시장 자료](docs/03_market_data.md) · [기준 비중](docs/04_saa.md) · [국면별 검정](docs/05_regimes.md) · [후속 진단](docs/05_1_diagnostics.md) · [예측 설계](docs/06_research_design_v02.md) · [예측 결과](docs/07_h2_forecast.md)

</details>
