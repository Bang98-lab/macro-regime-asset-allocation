# Macro-Regime Asset Allocation — Research Design v0.1
- 작성일: 2026-12-17
- 상태: 사전 연구계획 초안 (실측 데이터 수집 및 결과 검토 전)
- 목적: 공개 거시경제 데이터에 기반한 전술적 자산배분의 유효성을 원화 기준 모의운용으로 검증한다.

## 1. Research question

월말까지 공개된 미국 성장 및 물가 지표를 활용한 TAA가 동일 투자 유니버스의 고정 SAA 대비 거래비용 차감 후 다음 기간의 평균 초과수익을 개선하는가?

## 2. Literature

- 강태현 (2025), 거시경제 국면 분석을 통한 전술적자산배분 방법론 소개, 국민연금연구원, 13쪽부터. https://institute.nps.or.kr/fileDown.do?atchFileId=FL25002412&atchFileSn=1#page=13
- Invesco, A Macro Approach to Navigating the Business Cycle. https://www.invesco.com/apac/en/institutional/insights/multi-asset/macro-approach-navigating-business-cycle.html
- Ilmanen, Maloney & Ross (2014), Exploring Macroeconomic Sensitivities. https://www.aqr.com/Insights/Research/Journal-Article/Exploring-Macroeconomic-Sensitivities
- Welch & Goyal (2008), A Comprehensive Look at the Empirical Performance of Equity Premium Prediction. https://doi.org/10.1093/rfs/hhm014
- Goyal, Welch & Zafirov (2024), A Comprehensive 2022 Look at the Empirical Performance of Equity Premium Prediction. https://doi.org/10.1093/rfs/hhae044
- Newey & West (1987), A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. https://doi.org/10.2307/1913610
- Federal Reserve Bank of St. Louis, FRED API Real-Time Periods. https://fred.stlouisfed.org/docs/api/fred/realtime_period.html

## 3. Hypotheses

- Primary (H3): H0: E[d_t] <= 0; H1: E[d_t] > 0, where d_t = net TAA return - net SAA return in KRW over the same holding interval. Intercept-only regression with Newey-West HAC covariance (proposed monthly lag 3; sensitivity 1 and 6), one-sided alpha 0.05. Report estimate, two-sided 95% CI, one-sided p-value, sample size and annualized economic magnitude.
- Supporting (H1): Equal conditional mean next-period returns across four macro regimes for each asset. Regime dummy regression and joint HAC Wald test; Holm adjustment across assets.
- Exploratory (H2): Lagged macro signals jointly predict next-period returns. HAC regression; compare out-of-sample prediction errors to historical-mean forecast. No causal claim.
- Supporting (H4): TAA minus SAA Sharpe ratio > 0. Paired stationary block bootstrap, resampling both returns and KRW risk-free proxy jointly. Proposed mean block length 6 months; sensitivity 3 and 12; 10,000 draws; report uncertainty. Secondary inference is exploratory unless multiplicity plan is finalized.
- Exploratory (H5): Relative performance under market stress; define stress signal before evaluation; report conditional active return and historical drawdowns. Do not select stress dates based on strategy performance.

## 4. Data and timing (proposed)

- Asset universe: ACWI, AGG, IEF, GLD, BIL; availability and redistribution rights pending verification.
- Macro inputs: INDPRO (US industrial production), CPIAUCSL (US CPI); ALFRED vintages as of decision cutoff. https://fred.stlouisfed.org/series/INDPRO and https://fred.stlouisfed.org/series/CPIAUCSL
- FX: KRW per USD, matched to explicitly documented valuation convention; DEXKOUS candidate. KRW risk-free proxy to be selected and documented.
- Each month's decision uses macro information available by the prior month-end cutoff; execute no earlier than next US trading session at a specified executable price. Align benchmark execution and valuation conventions. No future data or backward filling.
- Proposed regime signals: for the most recent common observation month available at the cutoff, calculate industrial production and CPI YoY growth rates and their changes relative to three months earlier, using the same as-of vintage. Positive vs nonpositive changes define the four regimes. These are momentum labels, not official recession dates.
- Development: 2010–2017; validation: 2018–2020; final historical holdout: 2021–2026-10 (70 monthly intervals if complete). Exact interval boundaries and warm-up determined before performance analysis. A historical holdout is not prospective live testing.

## 5. Portfolio policy (draft)

SAA: ACWI 45%, AGG 25%, IEF 15%, GLD 10%, BIL 5%. This is an illustrative policy, not an actual institution's allocation. TAA uses same universe and bounded deviations from SAA; numerical rules finalized before the holdout is opened. Rebalance monthly, no leverage or short sales, starting capital KRW 10 billion, no external flows, 10 bps per side of traded notional as illustrative transaction cost. Compare 0/10/25 bps sensitivity. Specify distribution, execution, cash and FX accounting before implementation; never double count distributions with adjusted price returns.

## 6. Deliverables and controls

- Research protocol, investment policy, data dictionary, reproducible code, tests, statistical results and investment report.
- Keep API keys and nonredistributable data out of Git. Record source, retrieval dates, vintages and checksums where permitted.
- Record every material research decision in Git before opening the final holdout; document any subsequent change and label revised results exploratory.
- No results exist yet. Data completeness, executable pricing, feasibility, risk-free proxy, stress rule, TAA weights and economic hurdle remain open. Freeze the final protocol before confirmatory analysis.
