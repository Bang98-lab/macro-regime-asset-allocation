# 미국 국채가 한국 투자자를 지켜 줬을까, 달러가 지켜 줬을까?

**달러로 본 주식 급락월에는 환율이 미국 중기 국채의 원화 수익에 평균 6.95%p를 더했다. 원화로 본 주식 급락월에는 0.57%p를 깎았다.** 두 기준으로 선정한 12개월 중 5개월만 겹쳤다.

![주식 급락월 선정 기준에 따라 달라지는 미국 국채와 달러의 기여](docs/krw_stress.svg)

[분석 보고서](docs/09_krw_findings.md) · [연구계획과 가설](docs/08_krw_design.md) · [분석 코드](krw_study.py) · [테스트](tests/test_krw_study.py)

## 100억 원 규모의 가상 균형형 펀드

글로벌 주식 45%, 미국 종합채권 25%, 미국 7~10년 국채 15%, 금 10%, 미국 단기 국채 5%를 매월 같은 비중으로 보유한다. 2008년 4월~2017년 12월 117개월을 원화로 평가했다.

| 운용 질문 | 개발 표본에서 확인한 결과 |
|---|---|
| 달러 단기 국채로도 비슷한 효과가 있었나? | 달러 기준 주식 급락월에 중기 국채가 단기 국채를 평균 1.67%p 앞섰다. 97.5% 신뢰구간은 −1.29~+3.16%p로 우위를 확정하기 어렵다. |
| 평소 상관관계가 비슷하면 위기에도 비슷한가? | 비교 구간에서 금과 중기 국채의 주식 상관계수는 모두 약 0.087이었다. 급락월에 주식과 함께 원화 손실을 본 횟수는 금 3회, 중기 국채 0회였다. |
| 달러를 얼마나 헤지할까? | 순선물환 프리미엄 0 가정에서 최악 10% 월의 평균 손실은 50% 헤지, 누적 최대낙폭의 크기는 25% 헤지에서 가장 작았다. |

**운용 판단은 헤지 도입 보류다.** 실제 과거 선물환 매도 호가를 확보하지 못해 순프리미엄을 연 −2%·0%·+2%로 가정했다. 세 경우 모두에서 연복리수익률 감소를 0.50%p 이내로 제한하면 다섯 후보 중 무헤지만 남았다. 이는 가상 펀드의 연구 조건이다. 2018년 이후 자료는 사용하지 않았다.

## 실행 방법

Python 3.12에서 저장소 최상위 폴더를 기준으로 실행한다. 테스트는 가상 데이터를 사용한다. 시장 자료를 처음 받을 때는 인터넷 연결이 필요하다.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python market_data.py
python krw_study.py
python krw_figure.py
```

[시장 자료 처리](docs/03_market_data.md)는 Yahoo Finance 수정종가와 FRED 원/달러 환율을 사용한다. 2010년 이후 개발 파일이 있으면 market_data.py를 생략할 수 있다. krw_study.py는 2008~2009년 파일을 별도로 준비한다. 최신 실행 폴더 또는 인수로 지정한 시장 자료 폴더 아래에 결과를 저장한다. 보고서에는 20261224T130011Z 실행 폴더와 확장 자료를 사용했다. 다운로드 시점에 따라 수정가격이 달라질 수 있다.

| krw_study 폴더의 파일 | 내용 |
|---|---|
| attribution.csv, diversification.csv | 월별 국채·환율 기여도와 급락기 자산 비교 |
| intervals.csv, sensitivity.csv | 두 검정의 블록별 신뢰구간과 급락월 정의별 결과 |
| hedges.csv, screen.csv | 90개 시나리오와 펀드 수익률 하한 점검 |
| krw_stress.svg | README 그래프를 다시 생성한 결과 |

## 이전 연구 기록

이 저장소는 거시지표를 활용한 전술적 자산배분 연구로 시작했다. [국면별 수익률 검정](docs/05_regimes.md)에서 유의한 차이를 찾지 못했고 [주식·채권 상대수익률 예측](docs/07_h2_forecast.md)의 성과는 학습 기간에 민감했다. 당시 [원화 환산 분석](docs/03_market_data.md)에서 단기 국채 ETF의 변동성이 통화에 따라 크게 달라진 점을 계기로 연구 질문을 바꿨다.

[이전 연구의 실행 순서](https://github.com/Bang98-lab/macro-regime-asset-allocation/blob/8bc076896c8a6282ab3ba9d7c516e9abadeb7cca/README.md#실행-방법) · [초기 계획](docs/01_research_design.md) · [기존 투자정책서](docs/02_investment_policy.md) · [기준 비중 분석](docs/04_saa.md) · [후속 진단](docs/05_1_diagnostics.md) · [예측 설계](docs/06_research_design_v02.md)

이전 분석을 재현하려면 시장 자료 준비 후 아래 명령을 추가한다.

```bash
python saa.py
python macro.py
python regime_test.py
python diagnostics.py
python design_audit.py
python forecast.py
```
