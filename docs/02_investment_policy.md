# Investment Policy Statement (IPS) — Balanced Global Multi-Asset Portfolio

- Version: 0.1
- Date: 2026-12-24
- Status: Draft — research assumptions, to be finalized before confirmatory testing
- Related document: [Research Design](01_research_design.md)

## 1. Investment mandate | 운용 위탁 조건

본 프로젝트는 국내 기관투자자로부터 원화 100억 원(KRW 10 billion)을 위탁받은 가상의 균형형 글로벌 멀티에셋 펀드를 설정한다. 공개된 거시경제 정보를 반영한 전술적 자산배분(TAA)이 장기 전략적 자산배분(SAA) 대비 운용성과를 개선하는지 검증한다. 실제 위탁운용 실적이나 특정 기관의 실제 운용지침을 의미하지 않는다.

| Item | Policy |
|---|---|
| Investor | Hypothetical Korean institutional investor |
| Investment objective | 장기 자본 성장과 하락 위험 관리 |
| Initial capital | KRW 10,000,000,000 |
| Investment horizon | 5 years or longer |
| Base currency | KRW |
| Universe | 상장 글로벌 멀티에셋 투자상품으로 제한 |
| External cash flows | No external subscriptions or redemptions |
| Management style | SAA policy portfolio plus rule-based TAA |
| Leverage / short selling | Prohibited |
| Currency hedge | None in the base case |
| Review frequency | Monthly monitoring; policy review before tests are frozen |

투자 기간은 가상의 운용 위탁 조건이며 연구 표본 분할 기간과 구분한다. 연금 지급 의무, 부채 구조와 ALM, 실제 고객의 위험 감내 수준은 모델링하지 않는다.

## 2. Objectives and benchmarks | 운용 목표와 비교 기준

- 장기 목표: 원화 기준의 자본 성장과 하락 위험 관리. 절대 목표수익률(예: 연 5%)을 근거 없이 확정하지 않는다. 목표수익률 및 정량적 위험한도는 개발 표본을 활용한 CMA와 위험 분석 이후 별도로 확정한다.
- 핵심 연구 목표: 동일한 투자 유니버스·운용 기간·평가 통화·거래 시점·비용 모형을 적용한 TAA와 SAA의 월간 순수익률을 비교한다.
- Policy benchmark (gross): 확정된 SAA 비중으로 구성하고 월별 정기 리밸런싱하는 ETF 총수익률 기반 복합 벤치마크. 포트폴리오 거래비용 차감 전 기준이며 공식 시장지수 복제나 ETF 자체 비용 차감 전 수익률이라고 주장하지 않는다.
- Investable SAA comparator (net): 동일 SAA 목표비중을 TAA와 동일한 체결·현금·거래비용 규칙으로 구현한 순수익률 시계열이다. H3/H4의 주 비교 대상이다.
- Secondary comparator: 60% ACWI + 40% AGG 고정 비중 전략을 보조 비교 기준으로 검토한다. 주 비교 기준을 사후에 교체하지 않는다.

## 3. Eligible investments | 투자 유니버스

| Ticker | Asset sleeve | Intended function | Important risk |
|---|---|---|---|
| ACWI | Global equity | 장기 자본 성장 | 주가, 환율 |
| AGG | US investment-grade aggregate bonds | 채권 분산투자 | 금리, 신용, 환율 |
| IEF | US Treasury 7–10 year | 국채 듀레이션 노출 | 금리, 환율 |
| GLD | Gold | 주식·채권과의 분산효과 검증 | 금 가격, 환율 |
| BIL | US Treasury bills 1–3 month | 단기자금 운용 | 환율, 단기금리 |

유니버스는 연구 범위를 위한 후보이다. 상장일, 데이터 확보 기간과 재배포 조건을 확인한 뒤 확정한다. AGG와 IEF의 국채 노출 중복을 점검한다. BIL은 USD 단기국채 ETF로서 원화 무위험자산이나 실제 원화 현금과 동일하지 않다. 미국 거시경제 지표를 글로벌 자산에 적용하는 한계 및 사후적으로 선정된 ETF 유니버스의 편향 가능성을 기록한다.

## 4. Strategic asset allocation | 전략적 자산배분

기존 연구계획서 v0.1의 가안은 다음과 같다. 비중은 확정된 최적해가 아니다.

| Ticker | Candidate SAA weight |
|---|---:|
| ACWI | 45% |
| AGG | 25% |
| IEF | 15% |
| GLD | 10% |
| BIL | 5% |
| Total | 100% |

개발 기간 자료만 사용하여 원화 기준 기대수익률 벡터, 공분산 행렬, 변동성, 상관관계를 산출한다. 최소분산·평균분산 최적화와 고정 비중 가안을 비교하고, 집중도 및 추정 기간에 따른 민감도를 검토한다. 표본 과거 평균은 미래 기대수익률의 불확실한 추정치임을 명시한다. SAA 기준비중의 최종 선정 절차와 위험 예산은 검증 표본 결과를 확인하기 전에 별도 문서로 정의하고, 최종 테스트 결과를 확인하기 전에 동결한다. 수익률을 최대화하기 위해 최종 테스트 구간에서 비중을 재선정하지 않는다.

## 5. Tactical asset allocation | 전술적 자산배분

- 월말까지 공개된 산업생산 및 물가 지표를 사용하여 다음 보유 기간의 목표비중을 결정한다.
- 모든 거시지표는 의사결정 시점의 정보 집합과 발표·수정 이력을 반영한다. 사용 가능한 공통 관측월과 거래일을 일치시킨다.
- TAA는 SAA 대비 제한된 비중 조정으로 정의한다. 국면별 비중 조정 규칙과 자산별 최소·최대 비중은 개발 단계에서 확정할 예정이다.
- 목표비중은 모두 0 이상이고 합계는 100%여야 한다. 차입, 공매도 및 초과 투자 금지. 실제 체결·비용·현금 잔액으로 사후 검증한다.
- 신호 누락 또는 실패 시 처리는 사전에 정의하며, 미래 값으로 결측치를 채우지 않는다. 예외 정책 확정 전에는 분석 실행의 오류로 기록한다.

## 6. Execution and valuation | 거래 집행과 평가

- Monthly rebalance: 월 1회. 정보 마감은 전월 말, 거래는 그 이후 최초 미국 거래일 또는 사전에 지정한 실행 가능 거래일. 구체적 가격 종류, 시각, 평가 기준은 데이터 계약서에서 검증 후 확정한다.
- Transaction cost: 체결금액의 10bp per side를 기본 가정으로 사용한다. 0/10/25bp 민감도 분석. 이는 실제 기관 수수료 견적이 아니며, 초기 편입 비용은 양 전략에 일관되게 적용한다.
- USD/KRW: USD 자산 가격과 배당을 원화로 평가한다. 원/달러 환율(USD 1단위에 해당하는 KRW 금액)의 방향, 거래 및 평가 시각을 명시한다. 환율 효과를 별도로 보고한다.
- Dividends: 가격 수익률과 배당을 합산하는 모형과 수정가격 총수익률 모형 중 구현 방식을 명확히 구분한다. 배당을 중복 반영하지 않는다.
- Accounting: 실제 보유수량을 추적할 경우 비수정 가격 및 배당·기업행위 자료에 기반해 현금을 관리한다. 수정가격만 이용한 첫 버전은 배당 재투자 가정의 모의 총수익률 엔진으로 표시하고 실제 체결수량 회계라고 주장하지 않는다.
- Limitations: 실제 세금, 환전 스프레드, 시장충격, 체결 지연은 기초 시뮬레이션에서 완전하게 반영하지 못할 수 있다. 비용 모형과 별도 분석 범위를 명시한다.

## 7. Performance measurement | 성과평가

- Net/gross returns, cumulative NAV index, CAGR, annualized volatility, Sharpe ratio, maximum drawdown.
- Active return, tracking error and information ratio against the designated benchmark/comparator.
- Asset-level return contributions and allocation attribution. Monthly attribution must reconcile with reported net active return under the stated convention; separately reconcile transaction costs and currency effect if decomposed.
- 원화 무위험수익률 대용 지표는 별도로 선정하며, 자산 유니버스의 BIL 수익률을 원화 무위험수익률로 대체하지 않는다.

## 8. Risk management | 위험관리

| Control | Measurement | Governance |
|---|---|---|
| Investment eligibility | Allowed tickers, nonnegative weights | 사전 주문 검증 |
| Full investment | Target weights sum to 100%, sufficient cash | 거래 및 평가 시 검증 |
| Concentration | Asset and asset-class weights | 허용 범위 확정 후 사전·사후 점검 |
| Market risk | Annualized volatility, VaR, ES/CVaR | 월간 모니터링 |
| Active risk | Tracking error, active weights | 월간 모니터링 |
| Drawdown | MDD and recovery period | 월간 모니터링 |
| Currency risk | USD/KRW contribution and unhedged exposure | 월간 모니터링 |
| Stress testing | Predefined historical and hypothetical scenarios | 정기 점검 |
| Data quality | Completeness, uniqueness, timing, NAV reconciliation | 매 배치 검증 |

시장위험 지표의 측정기간, 신뢰수준, 임계치 및 위반 대응은 개발 표본을 이용하여 확정한 후 테스트에 적용한다. 미확정 위험한도를 이미 충족했다고 보고하지 않는다. 한도 위반은 발생일·지표·값·조치 여부를 기록한다. 변동성, VaR 또는 ES는 투자 손실을 보장하는 한계값이 아니다.

## 9. Research integrity and governance | 연구 통제

- Primary hypothesis: Research Design H3, expected monthly net active return > 0. Use paired return differences and HAC inference; report effect size, confidence interval and p-value.
- Supporting/exploratory studies: Research Design H1, H2, H4, H5; separate exploratory findings from confirmatory conclusions and control relevant multiple comparisons.
- Proposed historical split: development 2010–2017; validation 2018–2020; final holdout 2021–2026-10. Exact dates depend on verified coverage and timing. Do not inspect the holdout to select strategy parameters, risk thresholds, universe, or primary comparison.
- Document assumptions, revisions, data sources and versions in Git. Freeze the protocol, IPS constants and code before evaluating the historical holdout. The historical holdout is not prospective live performance.
- Report statistical and economic significance independently. Establish the economic materiality threshold and strategy evaluation rule before final testing; do not infer that insignificant results prove the strategies are equal.
- No actual analysis results or distribution rights have been verified as of v0.1. Raw data and credentials must not be committed if publication is not authorized.

## 10. Decision log | 의사결정 기록

| Date | Decision | Status |
|---|---|---|
| 2026-12-24 | Balanced global multi-asset fund | Confirmed by project author |
| 2026-12-24 | KRW 10bn, KRW base, long-only, monthly rebalancing | Research assumptions |
| 2026-12-24 | Initial ETF universe and 45/25/15/10/5 SAA | Candidate |
| 2026-12-24 | Gross policy benchmark and net SAA comparator distinguished | Proposed methodology |
| Pending | Data rights, history and valuation conventions | Open |
| Pending | CMA, SAA selection rule and fixed weights | Open |
| Pending | Return hurdle, risk budget, limits and TAA rules | Open |
| Pending | Protocol and configuration freeze | Open |

## References

- CFA Institute, *Elements of an Investment Policy Statement for Institutional Investors*. https://rpc.cfainstitute.org/-/media/documents/article/position-paper/investment-policy-statement-institutional-investors.pdf
- 국민연금기금운용본부, 자산배분정책. https://fund.nps.or.kr/oprtplcy/astaprtplcy/getOHEC0004M0.do
- State Street, BIL fund information. https://www.ssga.com/us/en/institutional/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil
- Project research design: 01_research_design.md
