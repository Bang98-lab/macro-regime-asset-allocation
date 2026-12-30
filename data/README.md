# 데이터 명세서

[처음부터 실행](../README.md) · [실행 경로별 설명](../docs/pension/04_Reproduction.md) · [기준 검증 기록](../docs/pension/04_coverage.json)

[질문 1·2 공통일 입력](../docs/pension/04_2_Inputs.md) · [질문 3 거래일 전체 입력](../docs/pension/04_3_Rebalancing.md)

**적용 범위**　4단계 개발 자료의 시작일은 2008-03-31, 종료 경계는 2017-12-31이다. 마지막 미국 거래일은 2017-12-29다. 4단계에서는 일별 가격을 준비한다. [6단계](../docs/pension/06_Reproduction.md)에서 급락과 손실, 리밸런싱 성과를 계산한다. 이전 거시경제 연구 및 월간 예비분석 코드는 [보관 브랜치](https://github.com/Bang98-lab/macro-regime-asset-allocation/tree/archive/previous-research)에 보존했다.

## 실제 분석에 사용한 전체 시장 자료

| 자료 | 무엇을 측정하는가 | 출처 |
|---|---|---|
| ACWI | 글로벌 주식의 달러 수정종가 | Yahoo Finance |
| AGG | 미국 종합채권의 달러 수정종가 | Yahoo Finance |
| IEF | 미국 7~10년 국채의 달러 수정종가 | Yahoo Finance |
| GLD | 금 ETF의 달러 수정종가 | Yahoo Finance |
| BIL | 미국 1~3개월 단기국채의 달러 수정종가 | Yahoo Finance |
| DEXKOUS | 1달러당 원화 가격 | 연준 H.10 / FRED |

ETF 5종의 일별 수정종가와 원·달러 현물환율을 뉴욕증권거래소(XNYS) 거래일 달력에 맞춰 사용했다.

| 구간 | 가격 행 수(거래일) | ETF 가격 관측값(5종 합계) | 같은 날 환율 있는 거래일 |
|---|---:|---:|---:|
| 개발(2008-03-31~2017-12-29) | 2,458 | 12,290 | 2,435 |
| 검증(2017-12-29 종가~2025-12-31) | 2,012 | 10,060 | 1,989 |
| 합계(두 파일 기준) | 4,470 | 22,350 | 4,424 |

개발 마지막 날을 검증 시작 평가일로 다시 사용했다. 따라서 합계에는 2017-12-29가 두 번 들어 있다. 분석에는 실제 ETF 시세를 썼으며 합성 ETF는 설치 및 코드 점검에만 사용했다. 거시경제 지표, 선물환 호가, 금리 시계열은 최종 분석의 입력 범위에 포함하지 않았다.

### 공개 파일과 직접 확보할 파일

| 자료 | GitHub 공개 여부 | 확인 방법 |
|---|---|---|
| 원·달러 환율과 평가일 표 | 공개 | 아래 파일 목록 및 검증 구간 자료 |
| 실제 ETF 수정종가 | 재배포 제한으로 로컬 보관 | [개발 자료 확보](../docs/pension/04_Reproduction.md) · [검증 자료 확보](../docs/pension/07_Reproduction.md) |
| 분석 결과의 집계표와 입력 해시 | 공개 | [개발 결과](../docs/pension/06_results.json) · [검증 결과](../docs/pension/07_results.json) · [개발 입력 기록](../docs/pension/04_3_checks.json) · [검증 입력 기록](../docs/pension/07_inputs.json) |

실제 시세 확인 시 원본 개발 파일의 해시는 `4427c2b3f67e...`, 검증 파일은 `5c385c39f333...`로 시작한다. 가격 제공처가 수정종가를 개정하면 신규 다운로드 파일의 해시가 다를 수 있다. 이 경우 [개발 재현](../docs/pension/06_Reproduction.md)과 [검증 재현](../docs/pension/07_Reproduction.md)의 별도 실행 절차를 따른다.

## 검증 구간 자료

[7단계 재현 방법](../docs/pension/07_Reproduction.md) · [입력 식별값과 결측일](../docs/pension/07_inputs.json) · [검증 보고서](../docs/pension/07_Holdout.md)

[검증 구간 공개 환율 CSV](raw/holdout/fx.csv)는 2017-12-29부터 2025-12-31까지 2,089행이다. 2026-12-30 한국 시간에 [연준 H.10 DEXKOUS를 FRED에서 조회](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2017-12-29&coed=2025-12-31)한 파일이다. 출처는 Board of Governors of the Federal Reserve System (US), [South Korean Won to U.S. Dollar Spot Exchange Rate](https://fred.stlouisfed.org/series/DEXKOUS), Federal Reserve Bank of St. Louis다. 원자료의 공란을 유지했다. 개발 마지막 날과 겹치는 첫 환율을 대조했다.

미국 거래일 2,012일 중 원화 평가는 1,989일에 가능했다. 주간 평가일 5개, 월간 평가일 1개에서 환율이 누락됐다. 해당 날짜를 공유하는 구간을 양쪽 모두 제외했다. 달러 ETF 시세에는 결측이 없었다. 달러 평가와 매매에는 모든 미국 거래일을 사용했다.

ETF 5종은 Yahoo Finance의 달러 수정종가다. [검증 코드](../pension_holdout.py)에서 해당 구간 전체를 한 번에 받는다. 검증은 2017-12-29에 새로 시작한다. 서로 다른 시점에 받은 개발·검증 가격 수준을 이어 붙이지 않는다. 파일은 `data/local/step07/` 아래에 저장한다. GitHub에는 [검정 집계](../docs/pension/07_results.json)와 [시나리오별 성과](../docs/pension/07_policies.csv)를 게시했다.

## 1. 개발 구간 공개 파일 목록과 출처

행 수는 헤더를 뺀 값이다. 상대 경로는 이 폴더를 기준으로 읽는다.

| 파일 | 행 수 | 내용과 용도 |
|---|---:|---|
| [raw/early/fx.csv](raw/early/fx.csv) | 479 | 2008-03-03~2009-12-31, 환율 공란 16행 |
| [raw/late/fx.csv](raw/late/fx.csv) | 2,109 | 2009-12-01~2017-12-29, 환율 공란 83행 |
| [processed/fx_daily.csv](processed/fx_daily.csv) | 2,458 | 미국 거래일별 환율과 결측 표시. 관측 2,435일, 결측 23일 |
| [processed/endpoints.csv](processed/endpoints.csv) | 627 | 주간 509행과 월간 118행. 두 평가일 기준과 연속 구간 표시 |
| [examples/synthetic_etf.csv](examples/synthetic_etf.csv) | 2,458 | ETF 열의 형식과 결합 절차를 보여 주는 합성 가격 |
| `local/step04/` | 실행별 | 개인 환경에서 생성되는 데이터와 검증 기록. Git 추적 제외 |

### 원·달러 환율

Board of Governors of the Federal Reserve System (US), *South Korean Won to U.S. Dollar Spot Exchange Rate* [DEXKOUS], H.10, retrieved via [FRED, Federal Reserve Bank of St. Louis](https://fred.stlouisfed.org/series/DEXKOUS). [원출처 안내](https://www.federalreserve.gov/disclaimer.htm) · [FRED 이용 조건](https://fred.stlouisfed.org/legal/)

DEXKOUS에는 ‘Public Domain: Citation Requested’가 표시된다. 위 두 파일은 기존 연구에서 저장한 입력본이다. 후반 파일은 내려받은 값을 CSV로 다시 저장했다. 전반 파일의 정확한 수집 시각은 별도 기록이 없고 후반 파일의 실행 기록은 2026-12-24 13:00:11 UTC다. 검증 기준은 당시 입력 파일의 바이트다. [전반 원자료 조회](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2008-03-01&coed=2009-12-31)와 [후반 원자료 조회](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2009-12-01&coed=2017-12-31)에서 다시 받은 값은 개정·표시 정밀도에 따라 달라질 수 있다.

### ETF 가격

기존 연구는 Yahoo Finance의 USD 수정종가(Adj Close)를 사용했다. [가격 조정 설명](https://in.help.yahoo.com/kb/adjusted-close-sln28256.html)과 [재배포 제한](https://help.yahoo.com/kb/account/SLN2310.html)을 따른다. 실제 ETF 시세, 시세가 들어 있는 결합표와 해당 가격을 복원할 수 있는 자료는 공개 목록에서 제외한다. 코드의 MIT 라이선스가 외부 데이터의 사용 조건을 바꾸지 않는다.

## 2. 변수 설명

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

## 3. 검증 기록

[04_coverage.json](../docs/pension/04_coverage.json)의 sha256에는 기존 전·후반 ETF와 환율 파일 네 개의 해시가 있다. overlap은 중복 구간의 행 수, 관측 수와 최대 상대차(백만분율)를 저장한다. weekly와 monthly는 예정일·공통일 수, 인접 구간 수, 결측 날짜 목록을 저장한다.

로컬 `manifest.json`에는 source, synthetic_etf, rows, 가격 입력의 prices_sha256, 결합표의 panel_sha256, 두 환율 파일의 fx_sha256이 있다. synthetic_etf는 내장 예제 여부만 표시한다. 사용자가 넣은 가격의 출처나 진위를 자동 인증하지 않는다.

해시가 같으면 두 파일이 바이트 단위로 일치한다. 다를 때는 원자료 개정, 정밀도, 열 순서, 줄바꿈을 함께 확인한다. 파일에 손으로 값을 채워 기준 숫자에 맞추지 않는다.

## 4. RQ3 전용 입력

[4-3 재현 절차](../docs/pension/04_3_Rebalancing.md)에 따라 같은 download 폴더로 생성한다. 실제 가격은 개인별 로컬 폴더에만 저장한다.

- sessions.csv는 미국 거래일 2,458개를 모두 담는다. date, 5종 달러 수정종가, krw_per_usd, has_fx, monthly_review, quarterly_review, possible_fill 순이다. 환율 공란 23일은 원화 평가만 제외한다. possible_fill은 직전 거래일이 월말 판단일이었는지 나타낸다. 실제 매매 여부는 해당 계정의 정책이 결정한다.
- [review_calendar.csv의 공개본](../docs/pension/04_3_calendar.csv)은 판단일 review_date, 분기말 여부 quarterly_review, 판단일 환율 관측 여부 review_has_fx, 다음 미국 거래일 next_close, 해당일 환율 관측 여부 fill_has_fx를 담는다.
- [checks.json의 공개본](../docs/pension/04_3_checks.json)은 실행에 사용한 자료와 일정의 해시 및 관측 수를 담는다. 4-2와 4-3의 source_manifest가 같은지 확인한다.

## 개발 분석 출력

실제 시세로 만든 급락 경계와 검정 결과, 정책별 성과표, 일별 장부는 모두 `data/local/step06/`에 생성된다. [결과 파일 설명](../docs/pension/06_Reproduction.md)을 참고한다. [보고서](../docs/pension/06_Development.md)와 [집계 결과](../docs/pension/06_results.json)는 공개하며, ETF 가격과 날짜별 수익률은 제외한다.
