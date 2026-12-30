# 데이터 설명서 및 다운로드 방법

이 연구는 ETF 5종의 일별 수정종가와 원·달러 환율을 사용해 한국 투자자의 원화 기준 손익을 계산한다. 미국 거래일 달력으로 가격과 환율의 관측일을 맞춘다.

**데이터 흐름을 처음 보는 경우 [원본 CSV부터 최종 보고서까지의 전체 흐름도](../docs/pension/00_Project_Flow.md)를 먼저 읽는다.** 이 설명서의 1~4절에서는 데이터의 의미와 사용처를 확인할 수 있다. 실제 가격을 받아 분석을 실행하려면 5절부터 따라가면 된다.

## 전체 데이터 사전

**[전체 데이터 파일과 컬럼 설명](DATA_DICTIONARY.md)** · [컬럼 사전 CSV](data_dictionary.csv)

원본부터 성과표까지 기준 실행본의 CSV 33개 경로(개발·검증·공개 사본 포함), 파일별 컬럼 정의 274건을 정리했다. 각 파일의 출처 또는 생성 코드, 행 수, 자료형·단위, 분석 사용처, 결측 처리, 공개 여부를 볼 수 있다. JSON 설정·검증·집계 결과 필드도 전체 데이터 사전에 설명했다.

| 단계 | 파일 | 주요 컬럼과 이용 목적 |
|---|---|---|
| 원본 | `prices.csv` (직접 다운로드) | Date, ACWI, AGG, IEF, GLD, BIL: 날짜별 수정종가 |
| 원본 | [개발 전반](raw/early/fx.csv) · [개발 후반](raw/late/fx.csv) · [검증](raw/holdout/fx.csv) 환율 CSV | observation_date, DEXKOUS: 원·달러 환율 원본 및 결합 키 |
| 자료 시험 | [synthetic_etf.csv](examples/synthetic_etf.csv) | Date와 합성 가격 5종: 형식·결합 시험, 실증 분석에 사용하지 않음 |
| 전처리 | [fx_daily.csv](processed/fx_daily.csv) · [holdout_fx_daily.csv](processed/holdout_fx_daily.csv) | date, krw_per_usd, has_fx: 거래일별 원화 평가 가능 여부 |
| 전처리 | [endpoints.csv](processed/endpoints.csv) | frequency, scheduled_date, last_common_date, exact_pair, common_pair: 주·월 평가일과 원화 수익률의 유효 구간 |
| 전처리 | `panel.csv` | date, source, 5종 가격, 환율, has_fx: 가격·환율 결합 |
| 분석 입력 | `daily.csv` | 관측된 가격·환율, session_number: 원화 평가 가능 날짜 및 원래 거래일 위치 검증 |
| 분석 입력 | `weekly_pairs.csv`, `monthly_pairs.csv` | start_date/end_date, start_/end_ 가격·환율: 연속 평가일 수익률 검산 |
| 분석 입력 | `sessions.csv`, [04_3_calendar.csv](../docs/pension/04_3_calendar.csv) 및 로컬 `review_calendar.csv` | monthly_review, quarterly_review, possible_fill, review_date, next_close 등: 월말 판단과 다음 종가 매매 |
| 분석 | `weekly.csv`, `monthly.csv`, `weekly_common.csv` | ACWI 등 자산 수익률(소수), krw_per_usd(환율 수익률), valid_fx: 기간별 달러 수익률·원화 수익률 계산 |
| 분석 | `weekly_effects.csv` | stress, bond, fx, cross, event, *_effect_bp: 급락 분류·수익 분해·손실 차이 검정 |
| 결과 | `leave_one_event.csv` | event, weeks, mean_without_bp: 특정 급락 사건을 제외한 민감도 |
| 결과 | `ledger_base.csv` | usd, krw, signal, order_processed, gross_usd, fee_usd, w_*, policy: 비용·보유 비중 및 일별 장부 |
| 공개 결과 | [06_policies.csv](../docs/pension/06_policies.csv) · [07_policies.csv](../docs/pension/07_policies.csv) | cost_bp, policy, cagr, max_drawdown, es90, turnover_per_year 등: 정책 성과 비교 |
| 검증 및 집계 | [JSON 파일별 필드·사용처](DATA_DICTIONARY.md#json-설정검증-및-통계-결과) | 입력 해시·관측 기간·표본 수, 사전 설정, 가설검정 집계 및 진단 |

공개된 연구 CSV 10개는 저장소에 실제 파일로 포함되어 있다(새로 추가한 컬럼 사전 CSV와 별도). ETF 가격 및 해당 가격을 복원할 수 있는 파생 데이터는 공개하지 않고 로컬에서 생성한다. 설정과 계층형 통계 집계는 JSON으로 보존하여 기존 분석 코드와 검증 기록을 유지한다. 이전 연구 보관 브랜치의 데이터는 현재 분석의 입력이 아니다.

## 1. 원본 데이터와 사용하는 컬럼

### 1-1. ETF 가격 (Yahoo Finance)

아래 다섯 ETF는 가상의 해외자산 100억 원 포트폴리오를 구성한다. 목표 비중은 분석에서 정한 값이며 시장 데이터에서 가져온 값은 아니다.

| 종목 | 자산 | 목표 비중 | 연구에서 맡는 역할 | 원본 시세 |
|---|---|---:|---|---|
| ACWI | 글로벌 주식 | 60% | 위험자산, 주식 급락 주를 구분하는 기준 | [Yahoo Finance](https://finance.yahoo.com/quote/ACWI/history/) |
| AGG | 미국 종합채권 | 10% | 채권 분산 효과를 비교하는 자산 | [Yahoo Finance](https://finance.yahoo.com/quote/AGG/history/) |
| IEF | 미국 7~10년 국채 | 15% | 중기국채의 방어 효과와 환율 기여 분해 | [Yahoo Finance](https://finance.yahoo.com/quote/IEF/history/) |
| GLD | 금 | 10% | 평시 분산과 급락기 손실 방어 효과 비교 | [Yahoo Finance](https://finance.yahoo.com/quote/GLD/history/) |
| BIL | 미국 1~3개월 단기국채 | 5% | 중기국채·종합채권·금을 대신 보유할 비교 자산 | [Yahoo Finance](https://finance.yahoo.com/quote/BIL/history/) |

다섯 ETF의 원천 가격 자료는 같은 구조를 갖는다. 일별 가격 조회에서 제공되는 주요 항목 중 다음 두 항목을 사용한다.

| 원천 컬럼 | 의미 | 단위 | 사용 여부와 이유 |
|---|---|---|---|
| Date | 거래일 | YYYY-MM-DD | **사용** — 종목별 가격, 환율 및 거래일 달력을 같은 날짜에 결합 |
| Open | 시가 | USD | 미사용 — 시가 주문을 가정하지 않음 |
| High | 당일 고가 | USD | 미사용 — 일중 가격 변동을 연구하지 않음 |
| Low | 당일 저가 | USD | 미사용 — 일중 가격 변동을 연구하지 않음 |
| Close | 종가 | USD | 미사용 — 분배금 등을 고려한 보유기간 수익률은 수정종가로 계산 |
| Adj Close | 수정종가 | USD | **사용** — 분배금·분할 조정을 반영한 가격 변화율로 달러 기준 수익률 계산 |
| Volume | 거래량 | 주 | 미사용 — 거래량 기반 신호나 실제 시장 충격을 추정하지 않음 |

[yfinance](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)로 일별 데이터를 받은 뒤 각 종목의 Adj Close만 남긴다. 수정종가는 실제 과거 체결가와 다를 수 있는 조정 가격이다. 이 연구에서는 수익률과 비용 차감 백테스트에 사용하는 가격 대용치로 해석한다. 분배금을 이 가격에 다시 더하지 않는다.

저장되는 실제 입력 파일은 종목별 파일 다섯 개가 아니라 날짜별로 합친 CSV 두 개(개발, 검증)다.

```csv
Date,ACWI,AGG,IEF,GLD,BIL
```

ACWI부터 BIL까지의 열에는 해당 종목의 USD 수정종가가 들어간다. 원천 가격의 다른 항목은 입력 파일에 저장하지 않는다. 합성 예제는 동일 구조를 보여 주는 별개의 파일이다.

### 1-2. 원·달러 환율 (FRED DEXKOUS)

원출처는 미국 연방준비제도 이사회 H.10이며 [FRED DEXKOUS](https://fred.stlouisfed.org/series/DEXKOUS)를 통해 확보했다. 뉴욕 정오 기준 1달러당 원화 가격이다. 환율이 오르면 원화가 달러 대비 약해진 것이다.

| 원천 컬럼 | 자료형·단위 | 실제 사용처 |
|---|---|---|
| observation_date | 날짜 | ETF의 Date와 결합할 날짜 |
| DEXKOUS | 실수, KRW/USD | 달러 자산을 원화로 평가하고 환율 기여도를 계산 |

두 컬럼 모두 사용한다. 예를 들어 [검증 환율 원본](raw/holdout/fx.csv)의 첫 세 행은 다음과 같다.

```csv
observation_date,DEXKOUS
2017-12-29,1067.42
2018-01-01,
2018-01-02,1059.39
```

2017-12-29에는 1달러가 1,067.42원이었다. 원본의 공란은 관측값이 없다는 의미다. 0원으로 간주하거나 앞날의 환율로 채우지 않는다.

### 1-3. 미국 거래일 달력 (XNYS)

NYSE 거래일 일정은 [exchange-calendars](https://github.com/gerrymanoim/exchange_calendars)의 XNYS 달력에서 얻는다. [NYSE 휴장일 안내](https://www.nyse.com/trade/hours-calendars)도 참고한다.

| 사용하는 정보 | 용도 |
|---|---|
| 미국 거래일 날짜 | ETF 가격이 모두 있는지 검사하고 해당 날짜의 환율을 결합 |
| 주·월·분기의 마지막 거래일 | 주·월간 수익률 평가일 및 리밸런싱 판단일 |
| 판단일 다음 거래일 | 백테스트의 다음 종가 매매일 |

주말과 미국 증시 휴장일은 ETF 가격 표에 들어가지 않는다. 미국 증시가 열렸지만 환율이 없는 날짜는 원화 평가만 제외한다. 달러 평가와 매매 일정은 유지한다.

### 1-4. 관측 기간과 규모

| 구간 | 실제 가격 관측 기간 | 미국 거래일(가격 행) | ETF 가격 관측값(5종) | 환율 관측 거래일 |
|---|---|---:|---:|---:|
| 개발 | 2008-03-31~2017-12-29 | 2,458 | 12,290 | 2,435 |
| 표본 외 검증 | 2017-12-29~2025-12-31 | 2,012 | 10,060 | 1,989 |
| 합계(두 파일 기준) | | 4,470 | 22,350 | 4,424 |

검증 구간의 시작 가격은 2017-12-29 종가다. 개발의 마지막 날을 다시 사용하기 때문에 합계에 중복 포함된다. 실제 ETF 가격으로 계산했으며 합성 가격은 설치·검사에만 사용했다. 거시경제 지표, 선물환 시세, 별도 금리 시계열은 분석 입력에 포함하지 않았다.

## 2. GitHub에서 직접 열거나 내려받을 CSV

표의 파일 링크를 누른 뒤 GitHub의 Raw 또는 Download raw file을 선택하면 CSV를 받을 수 있다. 저장소 전체를 클론하거나 ZIP으로 받아도 공개 파일은 포함된다.

| 실제 공개 파일 | 자료 성격 | 행 수 | 사용하는 단계 |
|---|---|---:|---|
| [raw/early/fx.csv](raw/early/fx.csv) | 개발 전반 원본 환율 | 479 | 개발 입력 준비 |
| [raw/late/fx.csv](raw/late/fx.csv) | 개발 후반 원본 환율 | 2,109 | 개발 입력 준비 |
| [raw/holdout/fx.csv](raw/holdout/fx.csv) | 검증 원본 환율 | 2,089 | 검증 분석 입력 |
| [processed/fx_daily.csv](processed/fx_daily.csv) | 개발 미국 거래일에 맞춘 환율 | 2,458 | 개발 데이터 검증 |
| [processed/holdout_fx_daily.csv](processed/holdout_fx_daily.csv) | 검증 미국 거래일에 맞춘 환율 | 2,012 | 검증 데이터 확인용 (실행 시에는 원본 환율과 달력에서 재구성) |
| [processed/endpoints.csv](processed/endpoints.csv) | 개발의 주·월간 평가일, 인접 구간 유효성 | 627 | 평가일 준비·검증 |
| [04_3_calendar.csv](../docs/pension/04_3_calendar.csv) | 개발 월말 판단일과 다음 거래일 | 116 | 리밸런싱 일정 검증 |
| [examples/synthetic_etf.csv](examples/synthetic_etf.csv) | 합성 가격 예제 | 2,458 | 형식 확인 및 코드 시험 전용 |

행 수는 헤더를 제외한 값이다. **세 환율 원본은 이미 저장소에 포함돼 있으므로 분석을 다시 실행할 때 환율을 따로 내려받을 필요가 없다.** 실제 ETF의 수정종가는 제공처의 재배포 조건을 고려해 공개하지 않는다. 5절의 코드로 CSV를 직접 받을 수 있다.

분석 결과 중 [개발 정책별 성과표](../docs/pension/06_policies.csv)와 [검증 정책별 성과표](../docs/pension/07_policies.csv)도 각각 20행짜리 CSV로 공개한다. 집계 결과이므로 시장 원본 가격과 구별해서 읽는다.

## 3. CSV별 컬럼 설명과 전처리

원본 ETF 수정종가와 환율은 날짜 기준으로 결합한다. ETF 5종이 모두 같은 거래일에 있어야 한다. 가격은 유한한 양수이며 중복 거래일과 ETF 가격 결측을 허용하지 않는다. CSV는 UTF-8이고 날짜는 YYYY-MM-DD, 불리언은 True 또는 False다. 환율 결측은 공란으로 유지한다.

### 3-1. 일별 환율 (fx_daily.csv, holdout_fx_daily.csv)

원본의 observation_date를 date로, DEXKOUS를 krw_per_usd로 이름을 바꾸고 XNYS 거래일에 맞춘다.

| 컬럼 | 자료형·단위 | 무엇에 이용하는가 |
|---|---|---|
| date | 날짜 | ETF 가격의 거래일과 결합하는 키 |
| krw_per_usd | 실수, 원/달러 | 원화 환산 및 환율 수익률 |
| has_fx | 불리언 | 해당 거래일에 원화 평가가 가능한지 확인 |

[개발 일별 환율 CSV](processed/fx_daily.csv)의 실제 앞부분:

```csv
date,krw_per_usd,has_fx
2008-03-31,988.60,True
2008-04-01,979.00,True
2008-04-02,975.70,True
```

개발은 2,458행 중 환율 2,435일, 검증은 2,012행 중 환율 1,989일이 관측됐다. 각각 23거래일은 환율이 없다. 검증용 일별 CSV는 분석에 실제 사용한 거래일·환율·결측 표시만 추출해 공개한 확인용 자료다. ETF 가격이나 수익률은 들어 있지 않다. 이 표의 SHA-256은 `5d88cac6786dda8e3f8e5628a188d78538216ff0e62be53e8ded65201893d792`다.

개발 전반·후반 환율의 중복 구간인 2009년 12월 23행에서 날짜와 결측 위치, 22개 관측값이 같은지 검사한다. 2009-12-01 이전은 전반, 이후는 후반 파일에서 가져온다. 뉴욕 정오 환율과 ETF 종가의 관측 시각 차이는 남는다. 이 둘이 동시에 체결된다고 가정하지 않는다.

검증 일별 환율 표는 설치 후 다음 Python 코드로 원본에서 다시 만들 수 있다. 기존 공개 파일을 덮어쓰지 않고 별도로 생성해 비교한다.

```python
from pension_holdout import verify

fx = verify()
table = fx.to_frame()
table["has_fx"] = fx.notna()
table.reset_index().to_csv(
    "holdout_fx_daily_check.csv", index=False,
    float_format="%.2f", lineterminator="\n"
)
```

### 3-2. 주간·월간 평가일 (endpoints.csv)

| 컬럼 | 자료형 | 무엇에 이용하는가 |
|---|---|---|
| frequency | 문자열 | weekly(주간), monthly(월간)를 구분 |
| period | 문자열 | 기간 식별 키. 주간은 토요일~금요일, 월간은 달력월 |
| scheduled_date | 날짜 | 각 기간의 마지막 미국 거래일. 기본 평가일 |
| last_common_date | 날짜 또는 공란 | 해당 기간의 ETF와 환율이 함께 있는 가장 마지막 거래일. 대안 평가일 |
| has_fx | 불리언 | 기본 평가일의 환율 관측 여부 |
| exact_pair | 불리언 | 직전 기간과 이번 기간의 기본 평가일 모두에 환율이 있는지 검사 |
| common_pair | 불리언 | 직전 기간과 이번 기간 모두 대안 평가일이 있는지 검사 |

개발의 주간 예정일은 509개, 월간은 118개다. 첫 기간은 비교할 직전 기간이 없으므로 pair가 False다. 예정일 기준 주간 수익률 구간은 508개이며 이 중 원화 비교 가능한 구간은 496개다. 예를 들어 2010-12-31에 환율이 없으면 그 주와 다음 주의 exact_pair가 모두 False다. 중간 행을 삭제해 2주 수익률을 한 주로 처리하지 않는다. 대안으로 그 주의 마지막 공통일인 2010-12-30을 사용해 결과를 비교한다.

### 3-3. ETF 가격 및 일별 결합표 (개인 로컬에서 생성)

| 컬럼 | 자료형·단위 | 무엇에 이용하는가 |
|---|---|---|
| Date | 날짜 | 하루에 한 행인 가격 입력의 키 |
| ACWI | 실수, USD 수정종가 | 글로벌 주식 수익률, 급락 구분, 보유 비중 계산 |
| AGG | 실수, USD 수정종가 | 종합채권 수익률과 손실 비교 |
| IEF | 실수, USD 수정종가 | 중기국채 수익률, 손실 차이 및 달러·환율 기여 |
| GLD | 실수, USD 수정종가 | 금의 원화 수익률, 상관관계 및 손실 차이 |
| BIL | 실수, USD 수정종가 | 단기국채 대체 계정의 수익률과 손실 |

가격 파일의 여섯 열을 모두 사용한다. 개발 결합표 panel.csv는 Date를 date로 바꾸고, 위 다섯 가격 열에 krw_per_usd, has_fx, source를 붙인다. source는 download(온라인 요청), build(사용자 입력), demo(합성 예제) 중 어느 방식인지 기록하는 출처 표식이다. 수익률을 예측하는 변수로 쓰지 않는다.

[합성 가격 예제](examples/synthetic_etf.csv)의 첫 행:

```csv
Date,ACWI,AGG,IEF,GLD,BIL
2008-03-31,100.00,105.00,110.00,115.00,120.00
```

위 다섯 가격은 형식 설명용 가상값이다. 실제 시장 가격이 아니다. 합성 가격의 생성식은 열 순서 i와 거래일 순서 t를 각각 0부터 셌을 때 `(10000 + 500*i + (t*(i+2)) % 307) / 100`이다.

### 3-4. 매매 일정 (04_3_calendar.csv)

| 컬럼 | 자료형 | 무엇에 이용하는가 |
|---|---|---|
| review_date | 날짜 | 월말 종가로 리밸런싱 여부를 판단 |
| quarterly_review | 불리언 | 분기 복원 정책의 판단일인지 확인 |
| review_has_fx | 불리언 | 판단일에 원화 환율이 있는지 확인 |
| next_close | 날짜 | 판단일 다음 미국 거래일 종가로 매매 |
| fill_has_fx | 불리언 | 매매일에 원화 환율이 있는지 확인 |

매매용 로컬 sessions.csv에는 date, 다섯 ETF 가격, krw_per_usd, has_fx 외에 monthly_review, quarterly_review, possible_fill이 들어 있다. 마지막 세 열은 각각 월말 판단일, 분기말 판단일, 다음 거래일의 매매 가능 여부를 표시한다. 실제 주문 여부는 정책이 정한다. 환율을 보고 주문 시점을 소급 변경하지 않는다.

## 4. 어떤 연구 질문에 어떤 컬럼을 사용하는가

| 연구 질문 | 주요 입력 컬럼 | 계산하고 비교하는 값 |
|---|---|---|
| RQ1. 중기국채의 원화 방어는 채권 수익인가, 달러 강세인가? | IEF, krw_per_usd, 평가일 | IEF의 달러 수익률, 환율 수익률, 교차항 및 원화 수익률 |
| RQ2. 평시 분산 효과가 급락기에도 나타나는가? | ACWI, AGG, IEF, GLD, BIL, krw_per_usd, 주간 평가일 | 개발 ACWI 달러 주간 수익률의 하위 10% 경계, 급락 여부, 원화 상관, 각 방어자산을 BIL로 대체한 계정과의 원화 손실 차이 |
| RQ3. 리밸런싱 규칙에 따라 수익과 위험, 비용이 얼마나 달라지는가? | 다섯 ETF 일별 가격, krw_per_usd, 월말·분기말 판단일, 다음 거래일 | 일별 보유 비중과 원화 평가액, 거래비용 차감 연복리수익률, 최대낙폭, 꼬리손실, 회전율, 비중 이탈 |

가격 수준 자체에 가설검정을 하지 않는다. 두 평가일의 수정종가 비율에서 달러 수익률을, 환율 비율에서 환율 수익률을 계산한다.

- 달러 수익률 = 종료일 수정종가 / 시작일 수정종가 - 1
- 환율 수익률 = 종료일 환율 / 시작일 환율 - 1
- 원화 수익률 = (1 + 달러 수익률) × (1 + 환율 수익률) - 1

가령 ETF가 100달러에서 102달러로 오르고 원·달러 환율이 1,300원에서 1,274원으로 떨어졌다면, 달러 수익률은 +2%, 환율 수익률은 -2%다. 원화 수익률은 1.02 × 0.98 - 1 = -0.04%다. 이 숫자는 계산 방식 설명을 위한 가정이다. 실제 결과는 원본 수정종가와 환율로 산출한다.

모든 거래일의 가격으로 보유량을 이월하는 리밸런싱 백테스트와 매주 같은 원금에서 출발하는 손실 비교는 각각 계산한다. 거래비용률과 목표 비중은 분석 설정이며 관측한 시세 컬럼이 아니다. 가설, 검정 방법과 정책 설정은 [분석 계획](../docs/pension/05_Analysis_Plan.md)을 참고한다.

## 5. 실제 ETF 가격 다운로드

### 5-1. 실행 환경 준비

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

### 5-2. 개발·검증 가격을 각각 확보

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

### 5-3. 실제 분석에 사용한 파일 확인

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

### 5-4. 실제 데이터를 분석 입력으로 변환

다운로드 결과가 기준 해시와 일치했을 때 아래 순서로 실행한다. 개발 단계에서 출력된 `panel.csv`의 상위 폴더가 개발 입력 경로다.

```bash
python pension_data.py inputs data/local/step04/download-4427c2b3f67e
python pension_data.py rebalance data/local/step04/download-4427c2b3f67e
python pension_development.py data/local/step04/download-4427c2b3f67e
python pension_development.py data/local/step04/download-4427c2b3f67e --check
python pension_holdout.py run data/local/step07/download-5c385c39f333/prices.csv --check
```

다른 해시가 나오면 실제 출력된 폴더명으로 바꾼다. 개발 `inputs`, `rebalance`를 먼저 실행한 뒤 `pension_development.py`에 `--alternate`를 지정하고, 검증 `pension_holdout.py run`에는 `--check` 대신 `--alternate`를 지정한다. 원래 보고서의 결과와 구분하며 검증용 기준을 검증 구간에 맞춰 다시 선정하지 않는다. 개발 입력 확보가 실패한 경우, 사용 권한이 있는 동일 형식의 CSV가 있으면 `python pension_data.py build 파일경로.csv`로 결합 및 검사를 할 수 있다. 단, 이 경로는 전체 개발 분석용 download 폴더를 만들지 않는다. 검증은 동일 형식의 실제 CSV를 `pension_holdout.py run`에 지정할 수 있다. 세부 실행 옵션은 [개발 재현](../docs/pension/06_Reproduction.md)과 [검증 재현](../docs/pension/07_Reproduction.md)에 있다.

### 5-5. 웹에서 가격을 직접 확인할 때

1. 1절의 각 Yahoo Finance 종목 링크에서 Historical Data를 연다.
2. 해당 개발 또는 검증 기간을 선택하고 Frequency를 Daily로 지정한다.
3. 종가(Close)가 아닌 Adj Close 열을 확인한다.

웹 CSV 다운로드 가능 여부는 Yahoo Finance의 접근 조건과 구독 상태에 따라 달라진다. [Yahoo Finance 가격 조회 안내](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html) 참고. 본 저장소의 기본 재현 경로는 5-2의 코드다. 제공처의 이용 조건을 지켜야 하며, 요청이 실패하면 실제 데이터 확보에 실패한 것으로 처리한다. 합성 시세로 분석을 대신하지 않는다.

## 6. 원·달러 환율 다운로드 및 보존

원출처: Board of Governors of the Federal Reserve System (US), *South Korean Won to U.S. Dollar Spot Exchange Rate* (DEXKOUS), H.10, retrieved via [FRED, Federal Reserve Bank of St. Louis](https://fred.stlouisfed.org/series/DEXKOUS). 뉴욕 정오 관측 기준의 1달러당 원화 환율이다.

| 구간 | 저장소에 보존한 CSV | FRED 원본 CSV 조회 | 행 수 |
|---|---|---|---:|
| 개발 전반 | [raw/early/fx.csv](raw/early/fx.csv) | [2008-03-01~2009-12-31 다운로드](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2008-03-01&coed=2009-12-31) | 479 (공란 16) |
| 개발 후반 | [raw/late/fx.csv](raw/late/fx.csv) | [2009-12-01~2017-12-31 다운로드](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2009-12-01&coed=2017-12-31) | 2,109 (공란 83) |
| 검증 | [raw/holdout/fx.csv](raw/holdout/fx.csv) | [2017-12-29~2025-12-31 다운로드](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS&cosd=2017-12-29&coed=2025-12-31) | 2,089 (공란 91) |

위 저장소 CSV가 실제 분석에 사용한 환율 입력본이다. 프로젝트를 복제하면 함께 받을 수 있어 재현 시 환율을 새로 요청할 필요가 없다. FRED 조회 링크는 출처 확인과 별도 다운로드용이며, 새 파일로 기준 입력본을 덮어쓰지 않는다.

개발 전반 파일의 정확한 수집 시각은 별도 기록이 없고, 후반 파일은 2026-12-24 13:00:11 UTC 실행 기록이 있다. 후반 파일은 내려받은 값을 CSV로 다시 저장했다. 검증 환율은 2026-12-30 KST에 조회했다. 공란은 보존했으며 2017-12-29의 겹치는 환율을 대조했다. 새로 받은 값은 개정이나 표시 정밀도에 따라 달라질 수 있다.

## 7. 검증 기록

[04_coverage.json](../docs/pension/04_coverage.json)의 sha256에는 기존 전·후반 ETF와 환율 파일 네 개의 해시가 있다. overlap은 중복 구간의 행 수, 관측 수와 최대 상대차(백만분율)를 저장한다. weekly와 monthly는 예정일·공통일 수, 인접 구간 수, 결측 날짜 목록을 저장한다.

로컬 `manifest.json`에는 source, synthetic_etf, rows, 가격 입력의 prices_sha256, 결합표의 panel_sha256, 두 환율 파일의 fx_sha256이 있다. synthetic_etf는 내장 예제 여부만 표시한다. 사용자가 넣은 가격의 출처나 진위를 자동 인증하지 않는다.

해시가 같으면 두 파일이 바이트 단위로 일치한다. 다를 때는 원자료 개정, 정밀도, 열 순서, 줄바꿈을 함께 확인한다. 파일에 손으로 값을 채워 기준 숫자에 맞추지 않는다.

## 8. 로컬 파일과 공개 범위

| 위치 | 내용 |
|---|---|
| `data/local/step04/` | 개발 ETF 실제 가격·결합표·입력 검증 기록 |
| `data/local/step06/` | 개발 분석 결과와 일별 장부 |
| `data/local/step07/` | 검증 ETF 실제 가격·분석 결과와 일별 장부 |

실제 ETF 가격, 날짜별 수익률, 가격을 복원할 수 있는 자료는 Git 추적에서 제외한다. [개발 집계 결과](../docs/pension/06_results.json), [검증 집계 결과](../docs/pension/07_results.json), 입력 해시와 정책별 성과표는 공개한다.

- **환율:** DEXKOUS는 FRED에서 Public Domain: Citation Requested로 표시된다. [연준 원출처 안내](https://www.federalreserve.gov/disclaimer.htm) · [FRED 이용 조건](https://fred.stlouisfed.org/legal/)
- **ETF:** Yahoo Finance [수정종가 설명](https://in.help.yahoo.com/kb/adjusted-close-sln28256.html) · [재배포 관련 안내](https://help.yahoo.com/kb/account/SLN2310.html). 코드의 MIT 라이선스는 외부 데이터의 이용 조건에 적용되지 않는다.

[개발 결과 파일 및 재현](../docs/pension/06_Reproduction.md) · [검증 결과 파일 및 재현](../docs/pension/07_Reproduction.md) · [최종 보고서](../docs/pension/08_Committee.md)
