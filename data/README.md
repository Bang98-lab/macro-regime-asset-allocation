# 데이터 명세서 및 다운로드 방법

이 연구의 시장 데이터는 ETF 5종의 일별 달러 수정종가와 원·달러 환율이다. 아래 출처, 다운로드 명령, 저장 위치를 순서대로 따라가면 데이터를 준비할 수 있다.

[프로젝트 처음부터 실행](../README.md) · [개발 분석 재현](../docs/pension/06_Reproduction.md) · [검증 분석 재현](../docs/pension/07_Reproduction.md)

## 1. 전체 데이터 출처

| 종목·시계열 | 자산 | 사용 항목 | 원본 조회 |
|---|---|---|---|
| ACWI | 글로벌 주식 | USD 일별 Adj Close | [Yahoo Finance](https://finance.yahoo.com/quote/ACWI/history/) |
| AGG | 미국 종합채권 | USD 일별 Adj Close | [Yahoo Finance](https://finance.yahoo.com/quote/AGG/history/) |
| IEF | 미국 7~10년 국채 | USD 일별 Adj Close | [Yahoo Finance](https://finance.yahoo.com/quote/IEF/history/) |
| GLD | 금 | USD 일별 Adj Close | [Yahoo Finance](https://finance.yahoo.com/quote/GLD/history/) |
| BIL | 미국 1~3개월 단기국채 | USD 일별 Adj Close | [Yahoo Finance](https://finance.yahoo.com/quote/BIL/history/) |
| DEXKOUS | 원·달러 현물환율 | 일별 KRW/USD | [FRED](https://fred.stlouisfed.org/series/DEXKOUS) |
| XNYS | 미국 거래일 달력 | 거래일과 휴장일 | [NYSE](https://www.nyse.com/trade/hours-calendars) · [exchange-calendars](https://github.com/gerrymanoim/exchange_calendars) |

ETF는 Yahoo Finance의 가격을 Python의 [yfinance](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)로 요청했다. 환율의 원출처는 미국 연방준비제도 이사회 H.10이며 FRED를 통해 확보했다. XNYS 달력은 가격 관측일을 확인하고 주·월·분기말 평가일을 정하는 데 사용했다.

| 구간 | 가격 관측 기간 | 거래일 | ETF 가격 관측값(5종 합계) | 같은 날 환율이 있는 거래일 |
|---|---|---:|---:|---:|
| 개발 | 2008-03-31~2017-12-29 | 2,458 | 12,290 | 2,435 |
| 표본 외 검증 | 2017-12-29~2025-12-31 | 2,012 | 10,060 | 1,989 |
| 합계(두 파일 기준) | | 4,470 | 22,350 | 4,424 |

2017-12-29 종가는 검증 구간의 최초 평가에 다시 사용하므로 합계에 두 번 포함된다. 각 구간에 실제 ETF 가격을 사용했고, 합성 ETF 가격은 설치 및 코드 점검에만 사용했다. 거시경제 지표, 선물환 호가, 금리 시계열은 최종 분석의 입력에 포함하지 않았다.

## 2. 실제 ETF 가격 다운로드

### 2-1. 실행 환경 준비

GitHub에서 저장소를 클론하거나 ZIP으로 내려받은 뒤, `requirements.txt`와 `pension_data.py`가 있는 프로젝트 최상위 폴더에서 터미널을 연다. Python 3.12 환경을 사용한다. [requirements.txt](../requirements.txt)에 분석 패키지 버전을 고정했다(yfinance 0.2.66, exchange-calendars 4.11.1, pandas 2.2.3).

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

이후 Windows에서는 아래 모든 `python` 명령을 `.\.venv\Scripts\python.exe`로 바꾸어 실행한다. 가상환경을 활성화할 필요는 없다.

macOS/Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

두 다운로드 모두 인터넷 접근이 필요하다.

### 2-2. 개발·검증 가격을 각각 확보

먼저 이미 GitHub에 포함된 환율과 날짜 자료의 일치 여부를 확인한다. 이 명령은 ETF 가격을 다운로드하지 않는다.

```bash
python pension_data.py verify
python pension_holdout.py verify
```

이후 다음 두 명령으로 Yahoo Finance에서 실제 가격을 다운로드한다.

```bash
python pension_data.py download
python pension_holdout.py download
```

Windows PowerShell에서 그대로 복사할 명령은 다음과 같다.

```powershell
.\.venv\Scripts\python.exe pension_data.py verify
.\.venv\Scripts\python.exe pension_holdout.py verify
.\.venv\Scripts\python.exe pension_data.py download
.\.venv\Scripts\python.exe pension_holdout.py download
```

| 구간 | 실행 코드 | 요청 시작일 | 요청 종료일(미포함) | 저장 경로 |
|---|---|---|---|---|
| 개발 | [pension_data.py](../pension_data.py) | 2008-03-31 | 2018-01-01 | `data/local/step04/download-<해시 앞 12자리>/prices.csv` |
| 검증 | [pension_holdout.py](../pension_holdout.py) | 2017-12-29 | 2026-01-01 | `data/local/step07/download-<해시 앞 12자리>/prices.csv` |

두 코드에서 각각 ACWI, AGG, IEF, GLD, BIL을 한 번에 요청한다. 실제 요청 설정은 `interval="1d"`, `auto_adjust=False`, `threads=False`, `progress=False`, `ignore_tz=True`, `group_by="column"`이다. 요청 제한 시간은 개발 20초, 검증 30초다. 응답에서 **Adj Close** 열만 추출한다. 종료일은 yfinance의 규칙에 따라 미포함이며, 수정종가에는 분배금·분할 조정이 반영되므로 분배금을 다시 더하지 않는다.

가격 CSV의 헤더는 다음과 같다.

```csv
Date,ACWI,AGG,IEF,GLD,BIL
```

날짜별 다섯 가격이 모두 존재해야 한다. 각 가격은 유한한 양수이며, 거래일 중복이나 가격 결측을 허용하지 않는다. 개발·검증의 가격 수준은 이어 붙이지 않는다.

### 2-3. 실제 분석에 사용한 파일 확인

| 구간 | 기준 파일(로컬) | 행 수 |
|---|---|---:|
| 개발 | `data/local/step04/download-4427c2b3f67e/prices.csv` | 2,458 |
| 검증 | `data/local/step07/download-5c385c39f333/prices.csv` | 2,012 |

기준 SHA-256:

```text
개발  4427c2b3f67e4d396540260be4df6b5b31fc29e4bb2eccf995f285c462477754
검증  5c385c39f333da1a2f60a949f47e60f97f57646d4b98fcfecde832afae06a010
```

개발 입력의 해시는 [04_3_checks.json](../docs/pension/04_3_checks.json), 검증 입력의 해시와 조회 시각은 [07_inputs.json](../docs/pension/07_inputs.json)에 기록했다. 실제 검증 가격 조회 시각은 2026-12-30 01:24:29~01:24:44 KST다. 개발 다운로드의 정확한 조회 시각은 별도로 기록하지 않았으며, 입력 파일은 해시로 식별한다.

새로 다운로드하면 코드가 파일의 해시를 계산하고 해당 경로를 출력한다. 개발의 `OK download`는 결합표 `panel.csv` 경로를 표시하며 같은 폴더에 `prices.csv`와 `manifest.json`이 있다. 검증은 `prices.csv` 경로와 `matches reference = True` 또는 `False`를 표시한다. 기준과 같은 해시라면 위 파일과 바이트 단위로 같다. Yahoo Finance의 과거 수정종가 개정이나 데이터 형식 변경이 있으면 해시와 결과가 달라질 수 있다.

### 2-4. 실제 데이터를 분석 입력으로 변환

다운로드 결과가 기준 해시와 일치했을 때 아래 순서로 실행한다. 개발 단계에서 출력된 `panel.csv`의 상위 폴더가 개발 입력 경로다.

```bash
python pension_data.py inputs data/local/step04/download-4427c2b3f67e
python pension_data.py rebalance data/local/step04/download-4427c2b3f67e
python pension_development.py data/local/step04/download-4427c2b3f67e
python pension_development.py data/local/step04/download-4427c2b3f67e --check
python pension_holdout.py run data/local/step07/download-5c385c39f333/prices.csv --check
```

다른 해시가 나오면 실제 출력된 폴더명으로 바꾼다. 개발 `inputs`, `rebalance`를 먼저 실행한 뒤 `pension_development.py`에 `--alternate`를 지정하고, 검증 `pension_holdout.py run`에는 `--check` 대신 `--alternate`를 지정한다. 원래 보고서의 결과와 구분하며 검증용 기준을 검증 구간에 맞춰 다시 선정하지 않는다. 개발 입력 확보가 실패한 경우, 사용 권한이 있는 동일 형식의 CSV가 있으면 `python pension_data.py build 파일경로.csv`로 결합 및 검사를 할 수 있다. 단, 이 경로는 전체 개발 분석용 download 폴더를 만들지 않는다. 검증은 동일 형식의 실제 CSV를 `pension_holdout.py run`에 지정할 수 있다. 세부 실행 옵션은 [개발 재현](../docs/pension/06_Reproduction.md)과 [검증 재현](../docs/pension/07_Reproduction.md)에 있다.

### 2-5. 웹에서 가격을 직접 확인할 때

1. 1절의 각 Yahoo Finance 종목 링크에서 Historical Data를 연다.
2. 해당 개발 또는 검증 기간을 선택하고 Frequency를 Daily로 지정한다.
3. 종가(Close)가 아닌 Adj Close 열을 확인한다.

웹 CSV 다운로드 가능 여부는 Yahoo Finance의 접근 조건과 구독 상태에 따라 달라진다. [Yahoo Finance 가격 조회 안내](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html) 참고. 본 저장소의 기본 재현 경로는 2-2의 코드다. 제공처의 이용 조건을 지켜야 하며, 요청이 실패하면 실제 데이터 확보에 실패한 것으로 처리한다. 합성 시세로 분석을 대신하지 않는다.

## 3. 원·달러 환율 다운로드 및 보존

원출처: Board of Governors of the Federal Reserve System (US), *South Korean Won to U.S. Dollar Spot Exchange Rate* (DEXKOUS), H.10, retrieved via [FRED, Federal Reserve Bank of St. Louis](https://fred.stlouisfed.org/series/DEXKOUS). 뉴욕 정오 관측 기준의 1달러당 원화 환율이다.

| 구간 | 저장소에 보존한 CSV | FRED 원본 CSV 조회 | 행 수 |
|---|---|---|---:|
| 개발 전반 | [raw/early/fx.csv](raw/early/fx.csv) | [2008-03-01~2009-12-31 다운로드](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2008-03-01&coed=2009-12-31) | 479 |
| 개발 후반 | [raw/late/fx.csv](raw/late/fx.csv) | [2009-12-01~2017-12-31 다운로드](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2009-12-01&coed=2017-12-31) | 2,109 |
| 검증 | [raw/holdout/fx.csv](raw/holdout/fx.csv) | [2017-12-29~2025-12-31 다운로드](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2017-12-29&coed=2025-12-31) | 2,089 |

위 저장소 CSV가 실제 분석에 사용한 환율 입력본이다. 프로젝트를 복제하면 함께 받을 수 있어 재현 시 환율을 새로 요청할 필요가 없다. FRED 조회 링크는 출처 확인과 별도 다운로드용이며, 새 파일로 기준 입력본을 덮어쓰지 않는다.

개발 전반 파일의 정확한 수집 시각은 별도 기록이 없고, 후반 파일은 2026-12-24 13:00:11 UTC 실행 기록이 있다. 후반 파일은 내려받은 값을 CSV로 다시 저장했다. 검증 환율은 2026-12-30 KST에 조회했다. 공란은 보존했으며 2017-12-29의 겹치는 환율을 대조했다. 새로 받은 값은 개정이나 표시 정밀도에 따라 달라질 수 있다.

## 4. 파일 목록 및 데이터 이용 조건

| 파일 또는 폴더 | 행 수 | GitHub 포함 여부·용도 |
|---|---:|---|
| [raw/early/fx.csv](raw/early/fx.csv) | 479 | 공개, 관측 기간 2008-03-03~2009-12-31, 공란 16행 |
| [raw/late/fx.csv](raw/late/fx.csv) | 2,109 | 공개, 관측 기간 2009-12-01~2017-12-29, 공란 83행 |
| [raw/holdout/fx.csv](raw/holdout/fx.csv) | 2,089 | 공개, 검증 환율 원본 |
| [processed/fx_daily.csv](processed/fx_daily.csv) | 2,458 | 공개, 개발 거래일별 환율·결측 표시(관측 2,435일, 결측 23일) |
| [processed/endpoints.csv](processed/endpoints.csv) | 627 | 공개, 주간 509행·월간 118행 평가일과 연속 구간 |
| [examples/synthetic_etf.csv](examples/synthetic_etf.csv) | 2,458 | 공개, 코드 점검용 합성 가격(실제 분석에서는 사용하지 않음) |
| `local/step04/` | 실행별 | Git 추적 제외, 개발 ETF 실제 가격·결합표·검증 기록 |
| `local/step06/` | 실행별 | Git 추적 제외, 개발 분석 결과와 상세 장부 |
| `local/step07/` | 실행별 | Git 추적 제외, 검증 ETF 실제 가격·분석 결과와 상세 장부 |

행 수는 헤더 제외 기준이다. 다운로드한 실제 가격 및 날짜별 수익률은 GitHub에 올리지 않는다. [개발 집계 결과](../docs/pension/06_results.json), [검증 집계 결과](../docs/pension/07_results.json), [검증 정책별 성과](../docs/pension/07_policies.csv)와 입력 해시는 공개한다.

- **환율:** DEXKOUS는 FRED에서 Public Domain: Citation Requested로 표시된다. [연준 원출처 안내](https://www.federalreserve.gov/disclaimer.htm) · [FRED 이용 조건](https://fred.stlouisfed.org/legal/)
- **ETF:** Yahoo Finance [수정종가 설명](https://in.help.yahoo.com/kb/adjusted-close-sln28256.html) · [재배포 관련 안내](https://help.yahoo.com/kb/account/SLN2310.html). 실제 ETF 시세와 이를 복원할 수 있는 자료는 이용 조건을 고려해 공개 목록에서 제외했다. 코드의 MIT 라이선스가 외부 데이터의 이용 조건을 바꾸지는 않는다.

## 5. 변수 설명

CSV는 UTF-8이며 구분자는 쉼표, 소수점은 마침표다. 날짜는 `YYYY-MM-DD`이고 시간대가 없는 미국 거래일로 기록한다. 불리언은 `True` 또는 `False`다. 공란을 0으로 바꾸지 않는다.

### 환율 원본과 일별 표

| 파일 | 열 | 형식·단위 | 정의 |
|---|---|---|---|
| 원본 | observation_date | 날짜 | 뉴욕 정오 관측 기준일 |
| 원본 | DEXKOUS | 실수, 원/달러 | 1달러당 원화. 상승하면 원화 약세. 공란 허용 |
| 일별 | date | 날짜 | XNYS 거래일. 행마다 유일 |
| 일별 | krw_per_usd | 실수, 원/달러 | 해당 날짜의 DEXKOUS. 없으면 공란 |
| 일별 | has_fx | 불리언 | 같은 날 환율이 있으면 True |

**결합 순서**　두 환율 파일이 겹치는 2009년 12월의 23행에서 날짜, 결측 위치와 22개 관측값이 같은지 확인한다. 2009-12-01 이전은 전반 파일, 이후는 후반 파일에서 가져온다. XNYS 달력으로 다시 정렬한다. 뉴욕 정오 환율과 ETF 종가에는 시각 차이가 남는다. 당일 동시 체결을 가정하지 않는다.

### 주간·월간 평가일 표

| 열 | 형식 | 정의 |
|---|---|---|
| frequency | 문자열 | weekly 또는 monthly |
| period | 문자열 | 토요일~금요일 구간 또는 달력월. frequency와 함께 고유 키 |
| scheduled_date | 날짜 | 해당 기간 마지막 미국 거래일 |
| last_common_date | 날짜 또는 공란 | 같은 기간 안에서 환율도 있는 가장 늦은 거래일 |
| has_fx | 불리언 | scheduled_date에 환율이 있는가 |
| exact_pair | 불리언 | 직전 기간과 이번 기간의 예정일에 모두 환율이 있는가 |
| common_pair | 불리언 | 직전 기간과 이번 기간에 모두 공통일이 있는가 |

각 빈도의 첫 행에는 직전 기간이 없어 두 pair 값이 모두 False다. 예를 들어 2010-12-31에 환율이 없으면 그 주와 다음 주의 exact_pair가 모두 False다. 중간 행을 지운 뒤 2주를 한 주로 연결하지 않는다. 공통일 방식은 이 주의 평가일을 2010-12-30으로 옮긴다. 496개와 508개는 주간 구간 수이며 두 방식을 합산하지 않는다.

### ETF 입력과 개인별 결합표

| 열 | 자산 또는 의미 | 단위·조건 |
|---|---|---|
| Date | 가격 입력의 첫 열 | 거래일별 한 행, 오름차순 |
| ACWI | 글로벌 주식 | USD 수정종가 |
| AGG | 미국 종합채권 | USD 수정종가 |
| IEF | 미국 7~10년 국채 | USD 수정종가 |
| GLD | 금 | USD 수정종가 |
| BIL | 미국 1~3개월 국채 | USD 수정종가 |
| source | 결합 경로 | demo는 합성, build는 사용자 입력, download는 신규 요청 |

가격 입력에서는 위 Date와 다섯 티커 열만 허용한다. 실제 가격은 유한한 양수여야 하며 이미 조정된 가격에 분배금을 다시 더하지 않는다. `panel.csv`에서는 Date를 date로 바꾸고 source, krw_per_usd, has_fx를 붙인다. ETF 5종목이 모두 같은 거래일에 있어야 하며 환율이 빠진 행도 남긴다.

**합성 예제**　열 순서대로 0부터 센 번호를 i, 거래일 순서대로 0부터 센 번호를 t라 하면 가격은 `(10000 + 500*i + (t*(i+2)) % 307) / 100`이다. %는 나머지 연산이다. 실제 시장 변동을 추정하거나 상품별 성과를 비교하는 데 사용할 수 없다.

## 6. 검증 기록

[04_coverage.json](../docs/pension/04_coverage.json)의 sha256에는 기존 전·후반 ETF와 환율 파일 네 개의 해시가 있다. overlap은 중복 구간의 행 수, 관측 수와 최대 상대차(백만분율)를 저장한다. weekly와 monthly는 예정일·공통일 수, 인접 구간 수, 결측 날짜 목록을 저장한다.

로컬 `manifest.json`에는 source, synthetic_etf, rows, 가격 입력의 prices_sha256, 결합표의 panel_sha256, 두 환율 파일의 fx_sha256이 있다. synthetic_etf는 내장 예제 여부만 표시한다. 사용자가 넣은 가격의 출처나 진위를 자동 인증하지 않는다.

해시가 같으면 두 파일이 바이트 단위로 일치한다. 다를 때는 원자료 개정, 정밀도, 열 순서, 줄바꿈을 함께 확인한다. 파일에 손으로 값을 채워 기준 숫자에 맞추지 않는다.

## 7. RQ3 전용 입력

[4-3 재현 절차](../docs/pension/04_3_Rebalancing.md)에 따라 같은 download 폴더로 생성한다. 실제 가격은 개인별 로컬 폴더에만 저장한다.

- sessions.csv는 미국 거래일 2,458개를 모두 담는다. date, 5종 달러 수정종가, krw_per_usd, has_fx, monthly_review, quarterly_review, possible_fill 순이다. 환율 공란 23일은 원화 평가만 제외한다. possible_fill은 직전 거래일이 월말 판단일이었는지 나타낸다. 실제 매매 여부는 해당 계정의 정책이 결정한다.
- [review_calendar.csv의 공개본](../docs/pension/04_3_calendar.csv)은 판단일 review_date, 분기말 여부 quarterly_review, 판단일 환율 관측 여부 review_has_fx, 다음 미국 거래일 next_close, 해당일 환율 관측 여부 fill_has_fx를 담는다.
- [checks.json의 공개본](../docs/pension/04_3_checks.json)은 실행에 사용한 자료와 일정의 해시 및 관측 수를 담는다. 4-2와 4-3의 source_manifest가 같은지 확인한다.

## 8. 분석 출력

실제 시세로 만든 급락 경계와 검정 결과, 정책별 성과표, 일별 장부는 모두 `data/local/step06/`에 생성된다. [결과 파일 설명](../docs/pension/06_Reproduction.md)을 참고한다. [보고서](../docs/pension/06_Development.md)와 [집계 결과](../docs/pension/06_results.json)는 공개하며, ETF 가격과 날짜별 수익률은 제외한다.

검증의 미국 거래일 2,012일 중 원화 평가는 1,989일에 가능했다. 주간 평가일 5개, 월간 평가일 1개에서 환율이 누락됐다. 해당 날짜를 공유하는 구간을 양쪽 모두 제외했다. 달러 ETF 가격에는 결측이 없었으며 달러 평가와 매매에는 모든 미국 거래일을 사용했다. [검증 보고서](../docs/pension/07_Holdout.md) · [검증 재현](../docs/pension/07_Reproduction.md)
