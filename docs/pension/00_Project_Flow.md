# 프로젝트와 데이터의 전체 흐름

[프로젝트 첫 화면](../../README.md) · [데이터 출처·다운로드](../../data/README.md) · [전체 컬럼 사전](../../data/DATA_DICTIONARY.md)

이 페이지부터 읽으면 된다. 시장 데이터가 어떤 파일로 들어오고, 어느 코드에서 다음 파일이 만들어지고, 어떻게 가설검정과 백테스트 결과로 이어지는지를 순서대로 보여준다.

## 1. 연구 전체 순서

실제 문서 작업 순서는 [01 연구과제](01_Pension_Research_Brief.md) → [02 선행연구](02_Pension_Literature_Review.md) → [03 가설](03_Pension_Hypotheses.md) → [04 데이터 점검](04_Pension_Data_Audit.md) → [05 분석 계획 고정](05_Analysis_Plan.md) → [06 개발](06_Development.md) → [07 검증](07_Holdout.md) → [08 보고서](08_Committee.md)다. 04단계에서는 가격·환율 입력을 만들고 점검한다. 05단계에서 검정 방법과 매매 규칙을 확정한 뒤 실제 분석을 수행한다.

![연구 질문과 원본 데이터, 개발, 표본 외 검증, 최종 보고서](00_flow_overview.svg)

연구의 대상은 가상 국내 연기금의 해외자산 100억 원이다. 주식시장이 하락했을 때 중기국채의 원화 수익이 채권 가격과 환율 중 어디에서 나왔는지, 평소 분산 효과가 급락기에도 나타나는지, 주식 비중을 어떤 기준으로 복원할 때 비용과 위험이 어떻게 달라지는지를 분석한다.

**개발 구간**은 2008~2017년 자료로 급락 기준을 정하고 가설 및 정책을 분석한 기간이다. **검증 구간**은 2018~2025년의 별도 기간이다. 2017-12-29 종가는 검증의 첫 수익률 계산을 위한 시작 기준일로 다시 사용한다. 두 기간의 시세 수준을 연결하지 않고 각각 독립적으로 계산한다.

개발·검증 모두 실제 수정종가를 사용한다. 합성 예제는 코드 점검에만 쓰며 연구 결과에 포함하지 않는다. 아래 그림에서 파란 파일은 개인 환경에서 생성되고, 초록 파일은 GitHub에 있고, 노란 상자는 공개 집계와 보고서로 이어지는 결과다.

## 2. 개발 구간: CSV가 만들어지는 순서

![개발 구간의 환율 원본 및 ETF 수정종가에서 결합표, 입력 검산, 수익률, 급락 검정과 매매 장부까지](00_flow_development.svg)

### 실제 입력 및 출력의 위치

| 순서 | 원본 또는 직전 입력 | 수행 작업 | 만들어지는 파일 |
|---|---|---|---|
| 환율 준비 | [raw/early/fx.csv](../../data/raw/early/fx.csv), [raw/late/fx.csv](../../data/raw/late/fx.csv), XNYS 달력 | 중복 관측 검사, 개발 거래일 정렬, 주·월 평가일 선택 | [fx_daily.csv](../../data/processed/fx_daily.csv) 2,458행, [endpoints.csv](../../data/processed/endpoints.csv) 627행 |
| 실제 가격 확보 | [Yahoo Finance 종목별 시세](../../data/README.md) | 5종목 일별 Adj Close 다운로드, 거래일·가격 유효성 검사 | 로컬 download 폴더의 prices.csv 2,458행 |
| 날짜 결합 | 환율 수준 + ETF 가격 수준 | 거래일 기준 결합, 환율 결측 유지 | panel.csv 2,458행, manifest.json |
| RQ1·2 입력 검산 | 원본 가격·환율 결합본 + endpoints의 예정 평가일 | 완전 관측 날짜 및 연속 평가일의 시작·종료 수준 추출 | inputs 폴더의 daily.csv 2,435행, weekly_pairs.csv 496행, monthly_pairs.csv 115행, checks.json |
| 전체 일별 입력 | 같은 원본 가격·환율 + 월말 일정 | 모든 거래일 보존, 월·분기말 판단일 및 다음 거래일 표시 | rebalance 폴더의 sessions.csv 2,458행, review_calendar.csv 116행, checks.json; [04_3_calendar.csv](04_3_calendar.csv)는 일정 공개본 |
| 수익률·급락 | sessions와 가격 쌍 검산, 사전 계획 | 기간 수익률 계산, ACWI 급락 경계 산출 및 원화 환산 | weekly.csv 508행, monthly.csv 117행, weekly_common.csv 508행, [06_calibration.json](06_calibration.json) |
| 가설검정 및 민감도 | 위 수익률 표와 경계 | 급락 주 IEF/BIL 대체손실 비교, 수익 분해, 블록 재표집 검정, 사건 제외 비교 | weekly_effects.csv 508행, leave_one_event.csv 29행, [06_results.json](06_results.json)의 검정 결과 |
| 백테스트 | sessions.csv 전체 거래일 + [05_protocol.json](05_protocol.json)의 목표비중·비용·규칙 | 월말에 판단하고 다음 거래일 종가에 매매, 보유량 이월 | ledger_base.csv 12,290행(2,458×5), [06_policies.csv](06_policies.csv) 20행(5×4), 06_results.json의 정책 집계 |
| 개발 보고서 | 검정·정책 집계 | 결과 해석, 시각화 | [06_Development.md](06_Development.md) |

원본 ETF 가격 및 상세 수익률은 공개 재배포에서 제외했다. 위의 로컬 파일은 [개발 데이터 재현 방법](04_Reproduction.md)과 [개발 분석 실행](06_Reproduction.md)을 따라 생성할 수 있다. 환율 전처리 표는 코드가 원본에서 다시 계산하여 저장소의 표와 검산한다. 실제 분석 코드는 같은 가격·환율 자료에서 pair와 sessions를 다시 구성하고 공개된 해시·검증 기록과 대조한다. 로컬 CSV를 수정해 강제로 읽어오는 방식이 아니다.

### 왜 두 갈래로 나누는가?

- 국채와 금의 **손실 방어 효과**를 알아볼 때는 매주 같은 원금에서 출발한 계정을 비교한다. 시작과 종료의 가격 수준이 모두 필요한 이유다.
- **리밸런싱 백테스트**는 실제 운용처럼 보유량을 다음 날로 넘긴다. 환율이 없는 날도 달러 기준 평가와 주문 처리는 가능하므로 전체 일별 거래일을 유지한다.

그래서 weekly_pairs.csv의 496행을 일별 백테스트에 넣지 않는다. 그리고 509개의 주간 평가일에서 연속 수익률이 508개 생기는 이유는 첫 평가일에는 직전 평가일이 없기 때문이다. 환율이 없는 양쪽 인접 구간을 제외하면 기본 방식의 원화 비교는 496개다.

## 3. 검증 구간: 개발 경계를 그대로 적용

![검증 구간의 원본 환율과 실제 가격으로 별도 수익률·백테스트 실행 후 최종 보고서까지 연결](00_flow_holdout.svg)

| 원본 또는 직전 입력 | 작업 | 출력 |
|---|---|---|
| [raw/holdout/fx.csv](../../data/raw/holdout/fx.csv) 2,089행 + XNYS 달력 | 거래일에 맞춰 환율 정리 | 원화 평가 1,989일; [holdout_fx_daily.csv](../../data/processed/holdout_fx_daily.csv) 2,012행은 확인용 공개 사본 |
| Yahoo Finance | 검증용 ETF 5종 가격 다운로드 | 별도 download 폴더의 prices.csv 2,012행 |
| 검증 가격 + 검증 환율 | 일별 결합·매매 일정 산출 | holdout 폴더의 sessions.csv 2,012행 |
| sessions.csv | 주·월 수익률 계산 | weekly.csv 417행, monthly.csv 96행, weekly_common.csv 417행 |
| 위 수익률 + [06_calibration.json](06_calibration.json) | 고정 개발 경계를 적용; 같은 검정·민감도 분석 | weekly_effects.csv 417행, leave_one_event.csv 26행, [07_results.json](07_results.json)의 검정 집계 |
| sessions.csv + 사전 매매 규칙 | 전체 거래일 백테스트 | ledger_base.csv 10,060행(2,012×5), [07_policies.csv](07_policies.csv) 20행, 07_results.json의 정책 집계 |
| 개발·검증 결과표와 일별 장부 | 기간 간 효과 비교, 비용 영향과 비중 이탈 기간 검산 | [07_Holdout.md](07_Holdout.md), [07_comparison.svg](07_comparison.svg), [08_diagnostics.json](08_diagnostics.json), [08_trading.svg](08_trading.svg) |
| 분석 집계와 그래프 | 최종 투자위원회 검토안 작성, 인쇄용 출력 | [08_Committee.md](08_Committee.md), [08_Committee.html](08_Committee.html) |

검증 기간의 마지막 미완결 주는 주간 분석에서는 제외되지만 월간 평가와 일별 매매에는 남긴다. [검증 자료 다운로드·실행](07_Reproduction.md) → [최종 보고서 검산](08_Reproduction.md) 순으로 재현할 수 있다. 원래의 검증 결과만 재현한다면 공개된 06_calibration.json을 쓰므로 개발 ETF를 다시 내려받을 필요가 없다.

## 4. CSV 행이 수익률과 검정 결과로 변하는 예시

아래 숫자는 관계를 이해하기 위한 설명용이다. 환율 973.50원과 975.80원은 공개 [원본 환율 CSV](../../data/raw/early/fx.csv)의 실제 값이고, 같은 날짜에 표시한 ETF 가격은 계산 설명을 위한 가상값이다. 연구의 실제 ETF 가격 또는 실제 주별 실적이 아니다.

**원본 가격 CSV와 원본 환율 CSV**

| Date (prices.csv) | ACWI | AGG | IEF | GLD | BIL |
|---|---:|---:|---:|---:|---:|
| 2008-04-04 | 100 | 100 | 100 | 100 | 100 |
| 2008-04-11 | 96 | 100.5 | 102 | 99.5 | 100.1 |

| observation_date (fx.csv) | DEXKOUS |
|---|---:|
| 2008-04-04 | 973.50 |
| 2008-04-11 | 975.80 |

↓ **date로 결합하여 panel.csv 생성** (가독성을 위해 일부 열만 표시)

| date | ACWI | IEF | BIL | krw_per_usd | has_fx |
|---|---:|---:|---:|---:|---|
| 2008-04-04 | 100 | 100 | 100 | 973.50 | True |
| 2008-04-11 | 96 | 102 | 100.1 | 975.80 | True |

↓ **weekly_pairs.csv에서 시작·종료 가격 쌍을 구성하고 검산** (일부 열)

| start_date | end_date | start_ACWI | end_ACWI | start_krw_per_usd | end_krw_per_usd |
|---|---|---:|---:|---:|---:|
| 2008-04-04 | 2008-04-11 | 100 | 96 | 973.50 | 975.80 |

↓ **weekly.csv에서 가격 수준을 수익률로 변환** (저장 단위인 소수)

| start_date | end_date | ACWI | AGG | IEF | GLD | BIL | krw_per_usd | valid_fx |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 2008-04-04 | 2008-04-11 | -0.04 | 0.005 | 0.02 | -0.005 | 0.001 | 0.002363 | True |

가격표의 ACWI는 USD 수정종가다. 수익률 표에서 같은 이름의 ACWI는 종료가격 / 시작가격 - 1이다. 환율 열도 이 표에서는 수준이 아닌 수익률이다.

↓ **weekly_effects.csv에서 급락 여부와 손실 차이 생성** (일부 열, 설명용 계산)

| 컬럼 | 계산 예시 | 결과 |
|---|---|---:|
| stress | ACWI 달러 수익률 -4% ≤ 개발 급락 경계 약 -2.5594% | True |
| bond | IEF 달러 수익률 | 2.00% |
| fx | 975.80 / 973.50 - 1 | 0.2363% |
| cross | IEF 수익률 × 환율 수익률 | 0.0047% |
| base_krw | 기준 60/10/15/10/5 비중의 원화 수익률 | -1.8637% |
| IEF_to_BIL_krw | IEF 15%를 BIL에 옮긴 대체 계정 원화 수익률 | -2.1494% |
| IEF_effect_bp | 대체 계정 손실 - 기준 계정 손실 | +28.57bp |

표의 소수 수익률은 보기 편하게 %로 환산했다. 이처럼 한 주의 원화 손실 감소액을 계산하고 실제 유효 급락 주에 대해 평균과 신뢰구간, p값을 산출한다. 개발에서는 유효 급락 주 50개, 검증에서는 39개를 사용했다.

RQ3에서는 위 weekly_effects.csv를 입력으로 사용하지 않는다. **sessions.csv → 일별 장부 → 정책별 성과표**의 독립 경로를 따른다. 판단일 종가에 비중을 확인하여 주문을 결정하면 다음 거래일 종가에 처리하고 비용과 비중을 ledger_base.csv에 기록한다. 모든 기간의 장부를 종합한 결과가 06_policies.csv와 07_policies.csv다.

## 5. 마지막에 읽을 실제 결과

| 파일 | 무엇을 알 수 있나 |
|---|---|
| [06_calibration.json](06_calibration.json) | 개발 구간에서 확정한 급락 경계 |
| [06_results.json](06_results.json) / [07_results.json](07_results.json) | 검정 결과, 신뢰구간, 환율 기여도, 민감도 및 정책 비교 |
| [06_policies.csv](06_policies.csv) / [07_policies.csv](07_policies.csv) | 전략 5개 × 비용 4개씩, 실제 집계 성과 |
| [08_Committee.md](08_Committee.md) | 두 기간 결과의 투자위원회 관점 해석, 한계와 운용 검토안 |

실제 주 검정에서 중기국채가 줄인 평균 손실액은 개발에서 +9.16bp(p=0.0061), 검증에서 +1.69bp(p=0.5798)였다. 검증에서는 귀무가설을 기각하지 못했다. 개발 결과를 검증 결과와 구별하여 보고서에 해석했다.

## 참고: 경로와 재현

그림에서 생략된 폴더는 [전체 데이터 사전](../../data/DATA_DICTIONARY.md)에 정확히 적었다. 로컬 기준 실행 경로는 다음과 같다. 새로 다운로드한 가격의 해시가 바뀌면 다른 폴더명이 나오며, 실제 다운로드 출력 경로를 사용해야 한다.

| 로컬 폴더 | 생성 파일 |
|---|---|
| data/local/step04/download-4427c2b3f67e/ | prices.csv, panel.csv, manifest.json |
| data/local/step04/inputs-4427c2b3f67e/ | daily.csv, weekly_pairs.csv, monthly_pairs.csv, checks.json |
| data/local/step04/rebalance-4427c2b3f67e/ | sessions.csv, review_calendar.csv, checks.json |
| data/local/step06/development-4427c2b3f67e/ | weekly.csv, monthly.csv, weekly_common.csv, weekly_effects.csv, leave_one_event.csv, ledger_base.csv, 06_calibration.json, 06_results.json, 06_policies.csv |
| data/local/step07/download-5c385c39f333/ | prices.csv |
| data/local/step07/holdout-5c385c39f333/ | sessions.csv, weekly.csv, monthly.csv, weekly_common.csv, weekly_effects.csv, leave_one_event.csv, ledger_base.csv, 07_results.json, 07_policies.csv |

공개된 시장 원자료는 환율 CSV이고 실제 ETF 시세는 제공처 이용 조건에 따라 로컬 CSV로만 확보한다. 모든 파일의 컬럼을 확인하려면 [데이터 사전 CSV](../../data/data_dictionary.csv)를 연다.
