# 연구 문서

**현재 연구**　[한국 기관투자자의 글로벌 멀티에셋 위험관리](pension/README.md)

국채와 달러의 기여를 분해하고 방어자산의 효과를 비교한 뒤, 주식 비중을 복원하는 다섯 정책을 검토한다. 현재 연구 문서는 `pension/`에 모았다. 이 폴더의 01~09번 파일은 앞서 진행한 연구의 기록이다.

[투자위원회 최종 보고서](pension/08_Committee.md) · [보고서 검산과 출력](pension/08_Reproduction.md) · [표본 외 검증 보고서](pension/07_Holdout.md) · [분석 재현](pension/07_Reproduction.md) · [개발 분석 재현](pension/06_Reproduction.md) · [현재 가설](pension/03_Pension_Hypotheses.md) · [분석 계획 v1.0](pension/05_Analysis_Plan.md) · [리밸런싱 설계](pension/04_3_Rebalancing.md) · [실행 안내](pension/04_Reproduction.md) · [프로젝트 첫 화면](../README.md)

## 연구 질문이 바뀐 과정

| 순서 | 연구 | 현재 연구에 남긴 내용 |
|---|---|---|
| 1 | 거시경제 국면과 전술적 자산배분 | 국면별 검정, 예측 불확실성과 기준 배분 검토 |
| 2 | 원화 기준 월간 예비분석 | 급락을 정의하는 통화에 따라 비교 날짜가 달라진다는 관찰 |
| 3 | [국채 만기와 환헤지 규모 검토](archive/fx/README.md) | 선물환 거래 조건과 비용을 입증하지 못해 환헤지율 검정을 제외한 근거 |
| 4 | [방어자산과 리밸런싱](pension/README.md) | 세 질문에 동일한 ETF와 현물환율을 사용하고, 월말 판단과 주문 시점을 구분 |

## 과거 예비분석

[월간 예비분석 보고서](09_krw_findings.md) · [당시 가설](08_krw_design.md) · [분석 코드](../krw_study.py) · [전체 실행 순서와 결과표](https://github.com/Bang98-lab/macro-regime-asset-allocation/blob/8d06c619c28ad1fb6d6482037267ebb8b2e04f6f/README.md)

2008년 4월~2017년 12월의 117개월을 사용한 예비분석에서는 달러와 원화 기준으로 정한 주식 급락월이 각각 12개였고, 그중 5개만 겹쳤다. 새 설계에서는 두 운용안에 같은 날짜를 적용한다. 당시의 자산 비중과 가상 헤지 비용은 새 정책의 확정값으로 쓰지 않는다.

<details>
<summary>예비분석 그래프와 거시경제 연구 이력</summary>

![월간 예비분석에서 급락월 선정 기준에 따라 달라진 미국 국채와 달러의 기여](krw_stress.svg)

이 저장소는 거시지표에 따른 전술적 자산배분 연구로 시작했다. 국면별 수익률의 유의한 차이를 찾지 못했고 주식·채권 상대수익률 예측은 학습 기간에 민감했다. 원화 환산 후 단기 국채의 변동성이 달라진 점에서 현재 연구 질문이 나왔다.

[초기 계획](01_research_design.md) · [투자정책서](02_investment_policy.md) · [시장 자료](03_market_data.md) · [기준 비중](04_saa.md) · [국면별 검정](05_regimes.md) · [후속 진단](05_1_diagnostics.md) · [예측 설계](06_research_design_v02.md) · [예측 결과](07_h2_forecast.md)

</details>
