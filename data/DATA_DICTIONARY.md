# 전체 데이터 사전

[데이터 출처와 다운로드](README.md) · [전체 컬럼 사전 CSV](data_dictionary.csv) · [연구 첫 화면](../README.md)

현재 main 브랜치 연구의 개발 기준 실행본과 표본 외 기준 실행본을 대상으로 한다. 이전 연구는 별도 보관 브랜치에 있어 여기서는 제외한다. 대체 다운로드 실행본은 같은 컬럼 구조를 사용한다. 실제 가격, 가격을 복원할 수 있는 날짜별 수익률·장부는 로컬에만 둔다. 이 문서와 컬럼 사전 CSV에는 컬럼 정의, 파일 경로와 행 수만 있다. 공개 시장 데이터는 환율 원본과 거래일 표이며, 결과 집계 및 설정·검증 기록은 별도로 구분한다.

## 파일별 전체 목록

| 단계 | 파일/데이터 종류 | 기준 행 수 | 사용 구분 |
|---|---|---|---|
| 원본 | [data/raw/early/fx.csv](../data/raw/early/fx.csv) | 479 | 개발 전반 / 공개 |
| 원본 | [data/raw/late/fx.csv](../data/raw/late/fx.csv) | 2,109 | 개발 후반 / 공개 |
| 원본 | [data/raw/holdout/fx.csv](../data/raw/holdout/fx.csv) | 2,089 | 검증 / 공개 |
| 원본 | `data/local/step04/download-4427c2b3f67e/prices.csv` | 2,458 | 개발 / 로컬 |
| 원본 | `data/local/step07/download-5c385c39f333/prices.csv` | 2,012 | 검증 / 로컬 |
| 시험 | [data/examples/synthetic_etf.csv](../data/examples/synthetic_etf.csv) | 2,458 | 개발 달력 / 공개 |
| 전처리 | [data/processed/fx_daily.csv](../data/processed/fx_daily.csv) | 2,458 | 개발 / 공개 |
| 전처리 | [data/processed/holdout_fx_daily.csv](../data/processed/holdout_fx_daily.csv) | 2,012 | 검증 확인용 / 공개 |
| 전처리 | [data/processed/endpoints.csv](../data/processed/endpoints.csv) | 627 | 개발 / 공개 |
| 전처리 | `data/local/step04/download-4427c2b3f67e/panel.csv` | 2,458 | 개발 / 로컬 |
| 분석 입력 | `data/local/step04/inputs-4427c2b3f67e/daily.csv` | 2,435 | 개발 / 로컬 |
| 분석 입력 | `data/local/step04/inputs-4427c2b3f67e/weekly_pairs.csv` | 496 | 개발 / 로컬 |
| 분석 입력 | `data/local/step04/inputs-4427c2b3f67e/monthly_pairs.csv` | 115 | 개발 / 로컬 |
| 분석 입력 | `data/local/step04/rebalance-4427c2b3f67e/sessions.csv` | 2,458 | 개발 / 로컬 |
| 분석 입력 | `data/local/step07/holdout-5c385c39f333/sessions.csv` | 2,012 | 검증 / 로컬 |
| 분석 입력 | [docs/pension/04_3_calendar.csv](../docs/pension/04_3_calendar.csv) | 116 | 개발 / 공개 |
| 분석 입력 | `data/local/step04/rebalance-4427c2b3f67e/review_calendar.csv` | 116 | 개발 / 로컬 |
| 분석 데이터 | `data/local/step06/development-4427c2b3f67e/weekly.csv` | 508 | 개발 / 로컬 |
| 분석 데이터 | `data/local/step06/development-4427c2b3f67e/monthly.csv` | 117 | 개발 / 로컬 |
| 분석 데이터 | `data/local/step06/development-4427c2b3f67e/weekly_common.csv` | 508 | 개발 / 로컬 |
| 분석 데이터 | `data/local/step07/holdout-5c385c39f333/weekly.csv` | 417 | 검증 / 로컬 |
| 분석 데이터 | `data/local/step07/holdout-5c385c39f333/monthly.csv` | 96 | 검증 / 로컬 |
| 분석 데이터 | `data/local/step07/holdout-5c385c39f333/weekly_common.csv` | 417 | 검증 / 로컬 |
| 분석 데이터 | `data/local/step06/development-4427c2b3f67e/weekly_effects.csv` | 508 | 개발 / 로컬 |
| 분석 데이터 | `data/local/step07/holdout-5c385c39f333/weekly_effects.csv` | 417 | 검증 / 로컬 |
| 분석 결과 | `data/local/step06/development-4427c2b3f67e/leave_one_event.csv` | 29 | 개발 / 로컬 |
| 분석 결과 | `data/local/step07/holdout-5c385c39f333/leave_one_event.csv` | 26 | 검증 / 로컬 |
| 분석 결과 | `data/local/step06/development-4427c2b3f67e/ledger_base.csv` | 12,290 | 개발 / 로컬 |
| 분석 결과 | `data/local/step07/holdout-5c385c39f333/ledger_base.csv` | 10,060 | 검증 / 로컬 |
| 공개 집계 | [docs/pension/06_policies.csv](../docs/pension/06_policies.csv) | 20 | 개발 / 공개 |
| 공개 집계 | [docs/pension/07_policies.csv](../docs/pension/07_policies.csv) | 20 | 검증 / 공개 |
| 공개 집계 | `data/local/step06/development-4427c2b3f67e/06_policies.csv` | 20 | 개발 / 로컬 복사본 |
| 공개 집계 | `data/local/step07/holdout-5c385c39f333/07_policies.csv` | 20 | 검증 / 로컬 복사본 |

33개 CSV 경로의 헤더 전체를 확인했다. 공개 파일의 로컬 복사본 및 기준 개발·검증 실행 파일이 각각 포함되어 있다. 출력 파일 행 수는 기준 실행본의 행 수다.

## 모든 CSV 컬럼의 정의

소수 수익률 0.01은 1%다. 1%p = 100bp. 1bp = 0.01% = 0.0001이다. 가격 수준(USD 수정종가), 환율 수준(KRW/USD), 수익률(소수)은 같은 열 이름이라도 파일에 따라 의미가 다르다. 각 표의 사용 목적은 컬럼이 계산에 들어가는지, 식별·검산에 쓰이는지 구분한다.

### 원본 환율

연준 H.10 / FRED에서 받은 실제 환율 보존본. 관측일의 환율이 비어 있을 수 있다.
생성 또는 출처: `FRED DEXKOUS 조회`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| observation_date | 날짜 | YYYY-MM-DD | FRED 뉴욕 정오 환율 관측일 | 날짜 결합·기간 식별 | 불허 |
| DEXKOUS | 실수 | KRW/USD | 1달러당 원화 현물환율 | 날짜별 달러 자산을 원화로 환산 | 허용; 공란 유지 |

해당 파일: [data/raw/early/fx.csv](../data/raw/early/fx.csv) (개발 전반, 479행) · [data/raw/late/fx.csv](../data/raw/late/fx.csv) (개발 후반, 2,109행) · [data/raw/holdout/fx.csv](../data/raw/holdout/fx.csv) (검증, 2,089행)

### 원본 ETF 수정종가

Yahoo Finance에서 다섯 종목의 Adj Close만 뽑아 날짜별로 정렬한 실제 시세. 시가·고가·저가·단순 종가·거래량은 미사용.
생성 또는 출처: `pension_data.py download / pension_holdout.py download`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| Date | 날짜 | YYYY-MM-DD | 미국 거래일 | 날짜 결합·기간 식별 | 불허 |
| ACWI | 실수 | USD 수정종가 | 글로벌 주식의 분배금·분할 조정 가격 | 급락 분류 및 수익·위험 계산; 가격비율로 수익률 계산 | 불허 |
| AGG | 실수 | USD 수정종가 | 미국 종합채권의 분배금·분할 조정 가격 | 단기국채 대체 손실 비교; 가격비율로 수익률 계산 | 불허 |
| IEF | 실수 | USD 수정종가 | 미국 중기국채의 분배금·분할 조정 가격 | 달러 수익·환율 기여와 손실 비교; 가격비율로 수익률 계산 | 불허 |
| GLD | 실수 | USD 수정종가 | 금의 분배금·분할 조정 가격 | 상관관계와 단기국채 대체 손실 비교; 가격비율로 수익률 계산 | 불허 |
| BIL | 실수 | USD 수정종가 | 미국 단기국채의 분배금·분할 조정 가격 | 대체 계정의 기준 자산; 가격비율로 수익률 계산 | 불허 |

해당 파일: `data/local/step04/download-4427c2b3f67e/prices.csv` (개발, 2,458행) · `data/local/step07/download-5c385c39f333/prices.csv` (검증, 2,012행)

### 합성 ETF 예제

실제 ETF 대신 사용할 수 있는 가격이 아니다.
생성 또는 출처: `pension_data.py demo / synthetic()`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| Date | 날짜 | YYYY-MM-DD | 시험용 미국 거래일 | 날짜 결합·기간 식별 | 불허 |
| ACWI | 실수 | 가상 가격 | 글로벌 주식에 대응하는 합성값 | 결합·검사 코드 시험만; 실제 성과 분석 미사용 | 불허 |
| AGG | 실수 | 가상 가격 | 미국 종합채권에 대응하는 합성값 | 결합·검사 코드 시험만; 실제 성과 분석 미사용 | 불허 |
| IEF | 실수 | 가상 가격 | 미국 중기국채에 대응하는 합성값 | 결합·검사 코드 시험만; 실제 성과 분석 미사용 | 불허 |
| GLD | 실수 | 가상 가격 | 금에 대응하는 합성값 | 결합·검사 코드 시험만; 실제 성과 분석 미사용 | 불허 |
| BIL | 실수 | 가상 가격 | 미국 단기국채에 대응하는 합성값 | 결합·검사 코드 시험만; 실제 성과 분석 미사용 | 불허 |

해당 파일: [data/examples/synthetic_etf.csv](../data/examples/synthetic_etf.csv) (개발 달력, 2,458행)

### 미국 거래일별 환율

거래일별 결측을 남긴 환율 표. 검증의 공개 표는 확인용이며 검증 코드는 원본에서 다시 만든다.
생성 또는 출처: `pension_data.fx_panel / pension_holdout.verify`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| date | 날짜 | YYYY-MM-DD | 미국 거래일 | 날짜 결합·기간 식별 | 불허 |
| krw_per_usd | 실수 | KRW/USD | 1달러당 원화 환율 수준 | 원화 환산 및 환율 수익률 계산 | 허용; 원화 평가 제외 |
| has_fx | 불리언 | True/False | 같은 날 환율이 관측되면 True | 원화 평가 가능 여부 | 불허 |

해당 파일: [data/processed/fx_daily.csv](../data/processed/fx_daily.csv) (개발, 2,458행) · [data/processed/holdout_fx_daily.csv](../data/processed/holdout_fx_daily.csv) (검증 확인용, 2,012행)

### 평가일과 인접 기간

평가일을 먼저 확정한 다음 환율 유무를 확인한다. 첫 기간의 pair는 False.
생성 또는 출처: `pension_data.fx_panel / pension_data_audit.endpoint_grid`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| frequency | 문자열 | - | weekly 또는 monthly | 주·월 빈도 구분 | 불허 |
| period | 문자열 | - | 토요일~금요일 주간 또는 달력월 | frequency와 함께 기간 식별 | 불허 |
| scheduled_date | 날짜 | YYYY-MM-DD | 해당 기간 마지막 미국 거래일 | 기본 평가일 | 불허 |
| last_common_date | 날짜 | YYYY-MM-DD | 해당 기간에 환율도 있는 가장 늦은 미국 거래일 | 대안 평가일 | 허용; 공통일 없을 때 |
| has_fx | 불리언 | True/False | 기본 평가일 환율 유무 | 원화 평가 가능 여부 | 불허 |
| exact_pair | 불리언 | True/False | 직전·현재 기간의 기본 평가일 모두 환율 관측 | 기본 연속 수익률 구간 유효 여부 | 불허 |
| common_pair | 불리언 | True/False | 직전·현재 기간 모두 공통일 있음 | 대안 연속 수익률 구간 유효 여부 | 불허 |

해당 파일: [data/processed/endpoints.csv](../data/processed/endpoints.csv) (개발, 627행)

### 가격·환율 결합표

ETF 다섯 종목과 같은 날 환율을 결합. 환율이 없는 거래일도 보존한다.
생성 또는 출처: `pension_data.py download`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| date | 날짜 | YYYY-MM-DD | 미국 거래일 | 날짜 결합·기간 식별 | 불허 |
| source | 문자열 | - | download, build 또는 demo로 입력 경로 구분 | 출처 검증; 수익률 설명변수 미사용 | 불허 |
| ACWI | 실수 | USD 수정종가 | 글로벌 주식의 분배금·분할 조정 가격 | 급락 분류 및 수익·위험 계산; 가격비율로 수익률 계산 | 불허 |
| AGG | 실수 | USD 수정종가 | 미국 종합채권의 분배금·분할 조정 가격 | 단기국채 대체 손실 비교; 가격비율로 수익률 계산 | 불허 |
| IEF | 실수 | USD 수정종가 | 미국 중기국채의 분배금·분할 조정 가격 | 달러 수익·환율 기여와 손실 비교; 가격비율로 수익률 계산 | 불허 |
| GLD | 실수 | USD 수정종가 | 금의 분배금·분할 조정 가격 | 상관관계와 단기국채 대체 손실 비교; 가격비율로 수익률 계산 | 불허 |
| BIL | 실수 | USD 수정종가 | 미국 단기국채의 분배금·분할 조정 가격 | 대체 계정의 기준 자산; 가격비율로 수익률 계산 | 불허 |
| krw_per_usd | 실수 | KRW/USD | 1달러당 원화 환율 수준 | 원화 환산 및 환율 수익률 계산 | 허용; 원화 평가 제외 |
| has_fx | 불리언 | True/False | 같은 날 환율이 관측되면 True | 원화 평가 가능 여부 | 불허 |

해당 파일: `data/local/step04/download-4427c2b3f67e/panel.csv` (개발, 2,458행)

### 완전 관측 일별 수준

환율까지 모두 관측된 2,435일. RQ1·2 입력 검증용이며 수익률 표가 아니다.
생성 또는 출처: `pension_data.py inputs`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| date | 날짜 | YYYY-MM-DD | 미국 거래일 | 날짜 결합·기간 식별 | 불허 |
| ACWI | 실수 | USD 수정종가 | 글로벌 주식의 분배금·분할 조정 가격 | 급락 분류 및 수익·위험 계산; 가격비율로 수익률 계산 | 불허 |
| AGG | 실수 | USD 수정종가 | 미국 종합채권의 분배금·분할 조정 가격 | 단기국채 대체 손실 비교; 가격비율로 수익률 계산 | 불허 |
| IEF | 실수 | USD 수정종가 | 미국 중기국채의 분배금·분할 조정 가격 | 달러 수익·환율 기여와 손실 비교; 가격비율로 수익률 계산 | 불허 |
| GLD | 실수 | USD 수정종가 | 금의 분배금·분할 조정 가격 | 상관관계와 단기국채 대체 손실 비교; 가격비율로 수익률 계산 | 불허 |
| BIL | 실수 | USD 수정종가 | 미국 단기국채의 분배금·분할 조정 가격 | 대체 계정의 기준 자산; 가격비율로 수익률 계산 | 불허 |
| krw_per_usd | 실수 | KRW/USD | 관측된 환율 수준 | 원화 환산 | 불허 |
| session_number | 정수 | 번호 | 전체 미국 거래일에서 1부터 센 행 번호 | 결측 제거 후 원래 거래일 위치 확인 | 불허 |

해당 파일: `data/local/step04/inputs-4427c2b3f67e/daily.csv` (개발, 2,435행)

### 주간·월간 시작/종료 가격 쌍

연속 예정 평가일 양쪽의 ETF 가격·환율이 모두 있는 구간만 남긴 입력. 주·월간 수익률을 독립적으로 검산한다.
생성 또는 출처: `pension_data.py inputs`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| start_date | 날짜 | YYYY-MM-DD | 직전 예정 평가일 | 날짜 결합·기간 식별 | 불허 |
| end_date | 날짜 | YYYY-MM-DD | 현재 예정 평가일 | 날짜 결합·기간 식별 | 불허 |
| start_ACWI | 실수 | USD 수정종가 | 시작 평가일 글로벌 주식 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| start_AGG | 실수 | USD 수정종가 | 시작 평가일 미국 종합채권 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| start_IEF | 실수 | USD 수정종가 | 시작 평가일 미국 중기국채 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| start_GLD | 실수 | USD 수정종가 | 시작 평가일 금 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| start_BIL | 실수 | USD 수정종가 | 시작 평가일 미국 단기국채 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| start_krw_per_usd | 실수 | KRW/USD | 시작 평가일 환율 수준 | 종료 환율 / 시작 환율 - 1로 환율 수익률 확인 | 불허 |
| end_ACWI | 실수 | USD 수정종가 | 종료 평가일 글로벌 주식 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| end_AGG | 실수 | USD 수정종가 | 종료 평가일 미국 종합채권 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| end_IEF | 실수 | USD 수정종가 | 종료 평가일 미국 중기국채 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| end_GLD | 실수 | USD 수정종가 | 종료 평가일 금 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| end_BIL | 실수 | USD 수정종가 | 종료 평가일 미국 단기국채 수정종가 | 종료값 / 시작값 - 1로 달러 수익률 확인 | 불허 |
| end_krw_per_usd | 실수 | KRW/USD | 종료 평가일 환율 수준 | 종료 환율 / 시작 환율 - 1로 환율 수익률 확인 | 불허 |

해당 파일: `data/local/step04/inputs-4427c2b3f67e/weekly_pairs.csv` (개발, 496행) · `data/local/step04/inputs-4427c2b3f67e/monthly_pairs.csv` (개발, 115행)

### 전체 거래일 매매 입력

전 거래일을 유지하는 입력. RQ1·2 수익률 생성, RQ3 보유량 이월·매매 시뮬레이션에 사용. 실제 매매는 정책이 결정한다.
생성 또는 출처: `pension_data.py rebalance / pension_holdout.py run`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| date | 날짜 | YYYY-MM-DD | 미국 거래일 | 날짜 결합·기간 식별 | 불허 |
| ACWI | 실수 | USD 수정종가 | 글로벌 주식의 분배금·분할 조정 가격 | 급락 분류 및 수익·위험 계산; 가격비율로 수익률 계산 | 불허 |
| AGG | 실수 | USD 수정종가 | 미국 종합채권의 분배금·분할 조정 가격 | 단기국채 대체 손실 비교; 가격비율로 수익률 계산 | 불허 |
| IEF | 실수 | USD 수정종가 | 미국 중기국채의 분배금·분할 조정 가격 | 달러 수익·환율 기여와 손실 비교; 가격비율로 수익률 계산 | 불허 |
| GLD | 실수 | USD 수정종가 | 금의 분배금·분할 조정 가격 | 상관관계와 단기국채 대체 손실 비교; 가격비율로 수익률 계산 | 불허 |
| BIL | 실수 | USD 수정종가 | 미국 단기국채의 분배금·분할 조정 가격 | 대체 계정의 기준 자산; 가격비율로 수익률 계산 | 불허 |
| krw_per_usd | 실수 | KRW/USD | 1달러당 원화 환율 수준 | 원화 환산 및 환율 수익률 계산 | 허용; 원화 평가 제외 |
| has_fx | 불리언 | True/False | 같은 날 환율이 관측되면 True | 원화 평가 가능 여부 | 불허 |
| monthly_review | 불리언 | True/False | 초일·종료일 제외 월말 판단일 | 월말 비중 판단 | 불허 |
| quarterly_review | 불리언 | True/False | 월말 판단일 중 3·6·9·12월 | 분기 정책 판단 | 불허 |
| possible_fill | 불리언 | True/False | 직전 거래일이 월말 판단일 | 다음 거래일 종가 매매 가능 여부 | 불허 |

해당 파일: `data/local/step04/rebalance-4427c2b3f67e/sessions.csv` (개발, 2,458행) · `data/local/step07/holdout-5c385c39f333/sessions.csv` (검증, 2,012행)

### 리밸런싱 일정

공개 일정은 로컬 일정의 복사본. 환율 관측 여부가 달러 매매 가능성을 결정하지 않는다.
생성 또는 출처: `pension_data.py rebalance`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| review_date | 날짜 | YYYY-MM-DD | 월말 종가 기준 판단일 | 주문 판단 | 불허 |
| quarterly_review | 불리언 | True/False | 판단일이 분기말인지 | 분기 정책 적용 | 불허 |
| review_has_fx | 불리언 | True/False | 판단일 환율 관측 여부 | 판단일 원화 평가 검사 | 불허 |
| next_close | 날짜 | YYYY-MM-DD | 판단일 다음 미국 거래일 | 주문 처리 시점 | 불허 |
| fill_has_fx | 불리언 | True/False | 다음 거래일 환율 관측 여부 | 체결일 원화 평가 검사 | 불허 |

해당 파일: [docs/pension/04_3_calendar.csv](../docs/pension/04_3_calendar.csv) (개발, 116행) · `data/local/step04/rebalance-4427c2b3f67e/review_calendar.csv` (개발, 116행)

### 주간·월간 수익률

weekly/monthly는 기본 예정일, weekly_common은 주간 마지막 공통일 기준이다. ACWI 등의 열은 수정종가가 아닌 소수 수익률이다. 마지막 미완결 검증 주는 제외.
생성 또는 출처: `pension_development.py / pension_holdout.py run`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| start_date | 날짜 | YYYY-MM-DD | 직전 기간 평가일 | 날짜 결합·기간 식별 | 불허 |
| end_date | 날짜 | YYYY-MM-DD | 현재 기간 평가일 | 날짜 결합·기간 식별 | 불허 |
| ACWI | 실수 | 소수 수익률 | 글로벌 주식의 종료 수정종가 / 시작 수정종가 - 1 | 급락 분류 및 수익·위험 계산 | 불허 |
| AGG | 실수 | 소수 수익률 | 미국 종합채권의 종료 수정종가 / 시작 수정종가 - 1 | 단기국채 대체 손실 비교 | 불허 |
| IEF | 실수 | 소수 수익률 | 미국 중기국채의 종료 수정종가 / 시작 수정종가 - 1 | 달러 수익·환율 기여와 손실 비교 | 불허 |
| GLD | 실수 | 소수 수익률 | 금의 종료 수정종가 / 시작 수정종가 - 1 | 상관관계와 단기국채 대체 손실 비교 | 불허 |
| BIL | 실수 | 소수 수익률 | 미국 단기국채의 종료 수정종가 / 시작 수정종가 - 1 | 대체 계정의 기준 자산 | 불허 |
| krw_per_usd | 실수 | 소수 수익률 | 종료 환율 / 시작 환율 - 1 | 환율 변동 기여 및 원화 수익률 | 허용; 양쪽 환율 중 하나 없을 때 |
| valid_fx | 불리언 | True/False | 양 평가일에 환율이 있어 환율 수익률을 계산할 수 있음 | 원화 손실·상관 검정 표본 선택 | 불허 |

해당 파일: `data/local/step06/development-4427c2b3f67e/weekly.csv` (개발, 508행) · `data/local/step06/development-4427c2b3f67e/monthly.csv` (개발, 117행) · `data/local/step06/development-4427c2b3f67e/weekly_common.csv` (개발, 508행) · `data/local/step07/holdout-5c385c39f333/weekly.csv` (검증, 417행) · `data/local/step07/holdout-5c385c39f333/monthly.csv` (검증, 96행) · `data/local/step07/holdout-5c385c39f333/weekly_common.csv` (검증, 417행)

### 급락 주별 손실 및 환율 기여

기본 예정 주 전체를 유지한다. 환율 결측 주와 비급락 주를 임의 삭제해 시계열을 압축하지 않는다.
생성 또는 출처: `pension_protocol.paired_effects / pension_development.allocation`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| start_date | 날짜 | YYYY-MM-DD | 급락 판정 주의 시작일 | 날짜 결합·기간 식별 | 불허 |
| end_date | 날짜 | YYYY-MM-DD | 급락 판정 주의 종료일 | 날짜 결합·기간 식별 | 불허 |
| valid_fx | 불리언 | True/False | 구간 환율 수익률 관측 가능 | 원화 비교 표본 | 불허 |
| stress | 불리언 | True/False | 개발 구간에서 고정한 ACWI 달러 하위 10% 경계 이하의 음수 수익 주 | 급락 주 분류 | 불허 |
| bond | 실수 | 소수 수익률 | IEF 달러 수익률 | RQ1 채권 자체 기여 | 불허 |
| fx | 실수 | 소수 수익률 | 원·달러 환율 수익률 | RQ1 환율 기여 | 허용; 환율 결측 |
| cross | 실수 | 소수 수익률 | IEF 달러 수익률 × 환율 수익률 | RQ1 교차항 | 허용; 환율 결측 |
| base_krw | 실수 | 소수 수익률 | 기준 고정 비중 계정의 원화 수익률 | RQ2 기준 손실 | 허용; 환율 결측 |
| IEF_to_BIL_krw | 실수 | 소수 수익률 | IEF 편입액 전부를 BIL로 대체한 계정의 원화 수익률 | RQ2 대체 계정 손실 | 허용; 환율 결측 |
| IEF_effect_bp | 실수 | bp | 대체 계정의 양의 손실 - 기준 계정의 양의 손실을 10,000배 | 양수이면 해당 자산 보유가 손실 감소; paired 검정 | 허용; 환율 결측 |
| AGG_to_BIL_krw | 실수 | 소수 수익률 | AGG 편입액 전부를 BIL로 대체한 계정의 원화 수익률 | RQ2 대체 계정 손실 | 허용; 환율 결측 |
| AGG_effect_bp | 실수 | bp | 대체 계정의 양의 손실 - 기준 계정의 양의 손실을 10,000배 | 양수이면 해당 자산 보유가 손실 감소; paired 검정 | 허용; 환율 결측 |
| GLD_to_BIL_krw | 실수 | 소수 수익률 | GLD 편입액 전부를 BIL로 대체한 계정의 원화 수익률 | RQ2 대체 계정 손실 | 허용; 환율 결측 |
| GLD_effect_bp | 실수 | bp | 대체 계정의 양의 손실 - 기준 계정의 양의 손실을 10,000배 | 양수이면 해당 자산 보유가 손실 감소; paired 검정 | 허용; 환율 결측 |
| event | 정수 | 사건 ID | 급락 사건 번호; 비급락 주는 0 | 연속 급락 사건 단위 민감도 | 불허 |

해당 파일: `data/local/step06/development-4427c2b3f67e/weekly_effects.csv` (개발, 508행) · `data/local/step07/holdout-5c385c39f333/weekly_effects.csv` (검증, 417행)

### 사건 하나씩 제외한 평균

급락 사건 단위 민감도 결과. 실제 주별 효과도 함께 로컬에 보관한다.
생성 또는 출처: `pension_protocol.episode_sensitivity`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| event | 정수 | 사건 ID | 제외 대상 급락 사건 번호 | 사건별 민감도 식별 | 불허 |
| weeks | 정수 | 주 | 제외 사건에 포함된 유효 급락 주 수 | 특정 사건의 표본 비중 확인 | 불허 |
| mean_without_bp | 실수 | bp | 해당 사건 제외 후 IEF 손실 감소 평균 | 단일 위기가 결과를 좌우하는지 확인 | 허용; 남은 표본이 없을 때 |

해당 파일: `data/local/step06/development-4427c2b3f67e/leave_one_event.csv` (개발, 29행) · `data/local/step07/holdout-5c385c39f333/leave_one_event.csv` (검증, 26행)

### 일별 백테스트 장부

기본 편도 비용 5bp에서 정책 5개를 각각 한 거래일에 한 행으로 기록. 정규화된 금액이므로 100억 원의 실제 계좌잔고와 혼동하지 않는다.
생성 또는 출처: `pension_rebalance.ledger / pension_development.backtests`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| date | 날짜 | YYYY-MM-DD | 미국 거래일 | 날짜 결합·기간 식별 | 불허 |
| usd | 실수 | USD | 매매 비용 차감 후 계정 평가액; 초기 1 USD로 정규화 | 일별 보유량·달러 가치 이월 | 불허 |
| krw | 실수 | KRW | 당일 USD 평가액 × 환율; 초기 달러 1 기준 | 원화 누적 성과와 위험 | 허용; 환율 결측 |
| signal | 불리언 | True/False | 해당일 종가 기준 다음 거래일에 처리할 주문 결정 여부 | 판단일 검산 | 불허 |
| order_processed | 불리언 | True/False | 직전 거래일의 주문이 이 날 처리되었는지 | 시차·매매일 검산 | 불허 |
| gross_usd | 실수 | USD | 매수·매도 금액 절댓값의 합 | 거래비용과 회전율 산출 | 불허 |
| fee_usd | 실수 | USD | 총 매매액 × 편도 비용률 | 수수료 차감 검산 | 불허 |
| w_ACWI | 실수 | 소수 비중 | 글로벌 주식의 비용 차감 후 보유 비중 | 보유 비중 합계 및 리밸런싱 검산 | 불허 |
| w_AGG | 실수 | 소수 비중 | 미국 종합채권의 비용 차감 후 보유 비중 | 보유 비중 합계 및 리밸런싱 검산 | 불허 |
| w_IEF | 실수 | 소수 비중 | 미국 중기국채의 비용 차감 후 보유 비중 | 보유 비중 합계 및 리밸런싱 검산 | 불허 |
| w_GLD | 실수 | 소수 비중 | 금의 비용 차감 후 보유 비중 | 보유 비중 합계 및 리밸런싱 검산 | 불허 |
| w_BIL | 실수 | 소수 비중 | 미국 단기국채의 비용 차감 후 보유 비중 | 보유 비중 합계 및 리밸런싱 검산 | 불허 |
| policy | 문자열 | - | hold, quarter, band, partial, asymmetric 중 하나 | 정책별 일별 장부 구분 | 불허 |

해당 파일: `data/local/step06/development-4427c2b3f67e/ledger_base.csv` (개발, 12,290행) · `data/local/step07/holdout-5c385c39f333/ledger_base.csv` (검증, 10,060행)

### 정책·비용별 백테스트 결과

5가지 정책 × 4가지 비용률. cagr, max_drawdown, es90, turnover_per_year는 100을 곱하면 %다. max_gap_pp는 이미 %p.
생성 또는 출처: `pension_development.backtests / pension_holdout.py run`.

| 컬럼 | 자료형 | 단위 | 의미 | 실제 사용처 | 결측 처리 |
|---|---|---|---|---|---|
| cost_bp | 정수 | bp | 편도 매매 비용 가정 | 비용 시나리오 비교 | 불허 |
| policy | 문자열 | - | hold(보유), quarter(분기 복원), band(밴드 전부 복원), partial(절반 복원), asymmetric(55~63% 전부 복원) | 규칙별 성과 비교 | 불허 |
| cagr | 실수 | 소수 수익률/년 | 원화 비용 차감 평가액의 연복리 성장률 | 장기 수익성 비교 | 불허 |
| max_drawdown | 실수 | 소수 손실률 | 관측 원화 평가액의 고점 대비 최대 하락률 | 누적 손실 비교 | 불허 |
| recovery_days | 정수 | 달력일 | 최대 낙폭 저점부터 이전 고점을 회복한 날까지 | 회복 기간 비교 | 허용; 미회복 |
| valid_months | 정수 | 월 | 연속 월말 원화 평가가 모두 가능한 구간 수 | ES 표본 확인 | 불허 |
| es90 | 실수 | 소수 손실률 | 월 수익률 하위 10%의 평균 손실; 경계 관측은 분할 반영 | 꼬리손실 비교 | 허용; 유효 월 부족 |
| turnover_per_year | 실수 | 소수/년 | 일별 총 매매액 / (2 × 매매 전 평가액)의 연간 합계 환산 | 거래 규모 비교 | 불허 |
| trades | 정수 | 거래일 | 실제 양의 회전율이 발생한 날 수 | 매매 빈도 비교 | 불허 |
| max_gap_pp | 실수 | %p | 주식 비중 60%와의 최대 절대 차이 | 목표 이탈 정도 | 불허 |
| outside_5pp_days | 정수 | 거래일 | 종가 주식 비중이 55~65% 밖인 날 수 | 비중 허용범위 이탈 기간 | 불허 |

해당 파일: [docs/pension/06_policies.csv](../docs/pension/06_policies.csv) (개발, 20행) · [docs/pension/07_policies.csv](../docs/pension/07_policies.csv) (검증, 20행) · `data/local/step06/development-4427c2b3f67e/06_policies.csv` (개발, 20행) · `data/local/step07/holdout-5c385c39f333/07_policies.csv` (검증, 20행)

## JSON 설정·검증 및 통계 결과

JSON은 원시 시장 데이터가 아니다. 분석 설정, 출처·파일 해시 및 계층형 집계 결과를 보존한다. 다음 항목은 공개 파일과 대응하는 로컬 사본의 내용과 사용 목적이다. 원본 시장 데이터는 위 CSV에서 확인한다.

| 파일 | 주요 필드와 의미 | 실제 이용 |
|---|---|---|
| [04_coverage.json](../docs/pension/04_coverage.json) | window, calendar: 기간·달력; sha256: 기존 원본 해시; sessions/same_date_fx: 거래일·환율 관측 수; overlap_etf/overlap_fx: 중복 관측·비교 수·최대 상대차(ppm); weekly/monthly: 예정·공통 평가일과 유효 인접 구간·예외 | 개발 원본과 날짜 무결성 검사 |
| [04_2_inputs.json](../docs/pension/04_2_inputs.json) | scope, fx, etf, calendar: 입력 범위 및 출처; source_manifest: 입력 식별; files: daily/weekly_pairs/monthly_pairs 행 수·해시 | RQ1·2 입력 검증 |
| [04_3_checks.json](../docs/pension/04_3_checks.json) | scope/etf/fx/source_manifest: 범위·출처; start/end/sessions/krw_marks: 기간·관측 수; monthly_reviews/quarterly_reviews: 판단일 수; missing_review_fx/missing_fill_fx: 환율 결측일; files: sessions/review_calendar 행 수·해시 | 전체 거래일 및 매매 일정 검사 |
| [05_freeze.json](../docs/pension/05_freeze.json) | version, sha256_lf: 사전 계획·코드·입력 기록 버전 및 LF 기준 해시 | 분석 전후 변경 방지 |
| [05_protocol.json](../docs/pension/05_protocol.json) | version/as_of: 계획 버전·일자; development/holdout: 기간·예정/유효 구간; assets/weights/reference_krw: 종목 순서·목표 비중·가상 원금; primary: 급락 분위수·검정 유의수준·최소 표본·효과 기준·HAC/블록·난수 시드; rebalance: 정책·밴드·매매 시차·비용·ES·성과 기준; simulation: 모의실험 설정 | 가설·검정·백테스트 고정 설정 |
| [05_power.json](../docs/pension/05_power.json) | version/synthetic_only/weeks/bootstrap_draws_per_path/seed: 모의실험 정보; rows: case, effect_bp, paths, mean_weeks, mean_events, deferred, rejected, rate_all, rate_tested(실험 조건·효과·표본·보류·기각률) | 가설검정의 모의실험 결과; 실제 시장 데이터 미사용 |
| [06_calibration.json](../docs/pension/06_calibration.json) | sample/protocol/plan_commit/해시/start/end: 개발 입력 식별; method/units: 선형 분위수·소수 수익률; windows: 각 급락 정의별 n·첫 시작일·마지막 종료일; cutoffs: 개발에서 계산한 6개 경계 | 검증 급락 경계를 재추정하지 않고 고정 |
| [06_results.json](../docs/pension/06_results.json) | 개발 기간·계획·입력 해시; coverage, rq1, rq2, comparisons, sensitivity, rq3 | 개발 표본 집계·검정·정책 성과 |
| [07_inputs.json](../docs/pension/07_inputs.json) | sample/etf/etf_start_utc/etf_end_utc/assets/prices_sha256: 가격 출처·조회 시각·종목·해시; fx/fx_url/fx_access_kst/fx_sha256: 환율 출처·조회·해시; calibration_commit/calibration_sha256: 개발 경계 식별; calendar: 거래일·원화 관측·결측일·주월간 인접 구간 수 | 검증 입력 무결성 |
| [07_results.json](../docs/pension/07_results.json) | 검증 기간 및 가격·환율·경계 해시, coverage, rq1, rq2, comparisons, sensitivity, rq3, exploratory | 표본 외 검정·백테스트·사후 탐색 표시 |
| [08_diagnostics.json](../docs/pension/08_diagnostics.json) | 06/07: 개발·검증; annual_cagr_spread: 비용률별 밴드-분기 연복리 차이(bp)·0비용 대비 변화(bp); outside_55_65_at_close: 정책별 이탈일 수, 연속 구간 수·최장 길이·해당 구간 시작/끝 | 최종 보고서 추가 진단 |

로컬 `manifest.json`은 source, synthetic_etf, rows, prices_sha256, panel_sha256, fx_sha256를 기록한다. 로컬 `inputs-…/checks.json`, `rebalance-…/checks.json`은 각각 위 04_2_inputs.json, 04_3_checks.json에 해당한다. 개발·검증 폴더의 calibration 및 results JSON은 위 공개 집계와 대응한다. 대체 시세 실행 시에는 해시와 집계가 달라질 수 있으므로 별도 폴더에 저장한다.

### 집계 결과의 주요 세부 필드 (06_results.json / 07_results.json)

| 객체·필드 | 의미 및 단위 |
|---|---|
| coverage: weekly, weekly_fx, monthly, monthly_fx, normal, stress_missing, missing_stress_usd_pct | 주·월 예정/환율 유효 구간 수, 평시 수, 환율 누락 급락 수 및 누락 구간 ACWI 달러 수익률 범위(%) |
| rq1: bond_pp, fx_pp, interaction_pp, total_pp, difference_pp, interval_pp | IEF 달러·환율·교차 기여, 원화 총 수익률, 환율-채권 차이 및 참고 구간(%p) |
| rq1: both_down, bond_down_fx_up, bond_up_fx_down, both_up, zeros | 두 수익률의 부호 조합별 유효 급락 주 수; zeros는 적어도 한 수익률이 0인 주 |
| rq2: status, stress_total, usable, episodes, zeros, mean_bp, interval_bp, p, valid, se_bp, material | 검정 상태, 전체/유효 급락 주, 사건 수, 효과 0인 주, 평균 손실 감소·신뢰구간·표준오차(bp), 양측 p값, 유효 재표집 수, 사전 최소 개선 기준 충족 여부 |
| rq2: largest_event_weeks, without_event_range_bp, lower_loss, higher_loss, loss_ief_bp, loss_bill_bp | 최대 사건 유효 주 수, 사건 제외 평균 범위(bp), IEF 보유 손실이 작거나 큰 주 수, 기준/대체 계정 평균 손실(bp) |
| comparisons: IEF/GLD/AGG의 weight, corr, volatility_delta_bp, joint_losses, mean_bp, per_invested_bp | 기준 비중(소수), 평시 원화 주식과의 상관계수, 대체 계정-기준 계정 평시 표준편차 차이(bp), 급락 주 동반 음수 수익 횟수, 손실 감소 평균(bp), 편입액 기준 효과(bp) |
| sensitivity.definitions | 여섯 급락 정의별 total/valid_fx/stress/missing_stress/used/mean_bp: 예정/환율 유효/급락/환율 누락/사용 구간 수 및 평균 효과(bp) |
| sensitivity.block_weeks | 블록 길이별 status/interval_bp/p: 검정 상태·구간(bp)·p값 |
| rq3: cost_bp, scenarios, path_draws | 기본 비용(bp), 전체 정책×비용 시나리오 수, 경로 재표집 수 |
| rq3.intervals: status, valid, es_delta, growth_delta | 참고 구간 상태·유효 경로 수; 분기 ES-밴드 ES 차이와 절반복원 CAGR-밴드 CAGR 차이의 estimate/interval(소수) |
| rq3.screen: status, band_es_lower, partial_checks, partial_candidate | 정책 점검 상태, 밴드 ES 비교 기준, 성장·회전율·ES·비중 제약의 충족 여부 및 후보 여부 |
| exploratory (검증만) | positive_ief_krw, positive_ief_krw_but_larger_account_loss, negative_ief_usd, negative_usd_positive_krw, larger_loss_despite_reversal: 조건별 주 수; smaller_loss_mean_bp, larger_loss_mean_bp: 손실 비교 방향별 평균 차이(bp). 사후 탐색이며 사전 가설검정과 구분 |

숫자가 없는 JSON 항목은 null로 기록될 수 있다. 미관측이나 검정 보류를 0으로 해석하지 않는다. 정확한 산식과 사전 기준은 [분석 계획](../docs/pension/05_Analysis_Plan.md)에서 확인한다.
