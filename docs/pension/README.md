# 방어자산과 리밸런싱 연구 문서

[전체 프로젝트 및 데이터 흐름도](00_Project_Flow.md) · [프로젝트 첫 화면](../../README.md) · [데이터 명세](../../data/README.md) · [이전 연구 보관본](https://github.com/Bang98-lab/macro-regime-asset-allocation/tree/archive/previous-research)

[투자위원회 최종 보고서](08_Committee.md) · [보고서 검산과 출력](08_Reproduction.md) · [표본 외 검증 보고서](07_Holdout.md) · [개발 보고서](06_Development.md) · [검증 재현 순서](07_Reproduction.md)

## 읽는 순서

| 단계 | 문서 | 핵심 내용 |
|---|---|---|
| 1 | [연구과제 정의서](01_Pension_Research_Brief.md) | 가상 연기금 해외자산 계정의 범위와 세 가지 운용 질문 |
| 2 | [선행연구 검토](02_Pension_Literature_Review.md) | 원화 환산, 국채의 위기 방어 효과, 기관 리밸런싱 사례 |
| 3 | [가설 명세서](03_Pension_Hypotheses.md) | 주 검정과 보조 비교의 구분, 기각 실패의 해석 |
| 4 | [데이터 점검](04_Pension_Data_Audit.md) | 개발 표본, 환율 결측, 미국 거래일과 평가 시각 |
| 4-2 | [국채와 달러 비교용 자료](04_2_Inputs.md) | 예정 평가일이 연속된 주간·월간 구간 |
| 4-3 | [리밸런싱 설계와 입력](04_3_Rebalancing.md) | 보유량 이월, 월말 판단과 다음 종가 매매, 다섯 정책과 거래비용 |
| 5 | [분석 계획 v1.0](05_Analysis_Plan.md) | 주 검정, 표본 외 검증, 정책별 허용폭과 합성 자료 검정력 점검 |
| 6 | [개발 결과](06_Development.md) · [재현](06_Reproduction.md) | 원화 손실 검정, 비용별 정책 비교, 별도 구현으로 교차 검산 |
| 7 | [표본 외 검증](07_Holdout.md) · [재현](07_Reproduction.md) | 개발 경계를 고정한 2018~2025년 손실 비교와 리밸런싱 |
| 8 | [투자위원회 검토안](08_Committee.md) · [인쇄본](08_Committee.html) · [검산](08_Reproduction.md) | 국채 만기, 거래비용과 연속 이탈 기간, 모의 운용 조건 |

4-1은 [기존 선물환 자료 조사](https://github.com/Bang98-lab/macro-regime-asset-allocation/blob/75ecad7a5e665de2e4335897643deeb118a99096/docs/archive/fx/README.md)로 보관했다. 환헤지율은 현재 검정 대상에서 제외했다.

## 같은 자료로 서로 다른 질문을 검증하는 방법

**질문 1·2**에서는 비교 원금을 기간마다 똑같이 둔다. 급락 경계에는 환율 유무와 관계없이 달러 수익률 508개를 모두 사용한다. 원화 평가일을 맞춰 국채의 수익 기여와 손실 감소액을 구분한다. [기본 점검 기록](04_coverage.json)과 [공통일 자료 해시](04_2_inputs.json)를 제공한다.

**질문 3**에서는 최초 배분 이후 보유량을 유지하고 주문이 있었을 때만 바꾼다. 판단일에 환율이 누락돼도 달러 기준 비중은 계산할 수 있다. [판단일 일정](04_3_calendar.csv)과 [전체 거래일 자료 해시](04_3_checks.json)를 제공한다.

## 실행과 검증

[처음 설치하기](../../README.md) → [재현 안내서](04_Reproduction.md) → [입력 생성](../../pension_data.py) → [매매 규칙](../../pension_rebalance.py)

[공통 설정](05_protocol.json) · [합성 실험 결과](05_power.json) · [검증 목록](05_freeze.json) · [테스트](../../tests/test_pension_protocol.py)

[개발 구간 분석](../../pension_development.py)과 [독립 계산](../../pension_crosscheck.py)에서 실제 시세와 날짜별 장부는 로컬에만 둔다. [개발 경계](06_calibration.json)와 [집계 통계](06_results.json)는 재현용으로 공개한다.

검증 구간은 [자료 기록](07_inputs.json)에서 날짜와 누락 위치를 확인할 수 있다. [검증 통계](07_results.json)와 [정책별 성과](07_policies.csv)를 [검산 코드](../../pension_comparison.py)로 대조한다.
