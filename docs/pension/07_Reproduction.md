# 7단계 검증 결과 재현하기

[결과 보고서](07_Holdout.md) · [자료 기록](07_inputs.json) · [개발 경계](06_calibration.json) · [분석 코드](../../pension_holdout.py) · [테스트](../../tests/test_pension_holdout.py)

개발 기간을 다시 계산할 필요는 없다. 7단계는 앞서 저장한 여섯 가지 급락 경계를 읽는다. 처음 내려받은 저장소에는 원·달러 환율과 집계표가 있다. ETF 수정종가는 별도 이용 권한이 필요하며 공개 파일에 포함하지 않았다.

| 하고 싶은 일 | 실행 순서 |
|---|---|
| 공개 데이터와 그림, 테스트 확인 | 1 |
| 새 시세로 같은 절차 실행 | 1 → 2 → 3 |
| 7단계의 원본 prices.csv 보유 | 1 → 3 |
| 결과 파일 읽기 | 4 |

## 1. 공개 자료로 점검

[저장소 설치 안내](../../README.md)를 따라 Python 3.12 가상환경과 패키지를 준비한다. 예시는 저장소 최상위에서 실행한다. 가상환경 활성화는 생략해도 된다.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe pension_holdout.py verify
.\.venv\Scripts\python.exe pension_comparison.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**macOS 또는 Linux**

```bash
.venv/bin/python pension_holdout.py verify
.venv/bin/python pension_comparison.py
.venv/bin/python -m unittest discover -s tests -v
```

다음 두 줄과 테스트 요약의 `OK`를 확인한다.

```text
OK holdout inputs | sessions=2012 | krw_marks=1989
OK development and holdout exhibits | checked public aggregates only
```

첫 명령은 분석 계획, 개발 경계, 환율 파일, 뉴욕증권거래소 달력과 결측 위치를 확인한다. 두 번째는 평균 손실과 기여도, 정책별 수익률 차이 및 [그림](07_comparison.svg)을 공개 집계표에서 대조한다. 이 점검만으로는 실제 ETF 가격에서 검정 결과를 다시 산출할 수 없다.

## 2. 검증용 ETF 자료 받기

[자료 출처와 이용 조건](../../data/README.md)을 확인한다. 가격 파일이 있으면 이 단계를 건너뛴다.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe pension_holdout.py download
```

```bash
# macOS 또는 Linux
.venv/bin/python pension_holdout.py download
```

Yahoo Finance에서 yfinance로 ACWI, AGG, IEF, GLD, BIL의 달러 수정종가를 한 번에 요청한다. 시작일은 2017-12-29, 종료 경계는 2026-01-01 미포함이다. 배당을 다시 더하지 않는다. 다운로드가 실패하면 응답 제한이 해제된 뒤 다시 시도하거나 이용 가능한 동일 형식의 단일 원본을 사용한다. 데이터가 부족할 때 합성 예제로 대체하지 않는다.

`OK download` 뒤의 **prices.csv까지 포함한 경로**와 `matches reference` 값을 확인한다. 파일의 열 순서는 `Date,ACWI,AGG,IEF,GLD,BIL`이며 날짜는 YYYY-MM-DD다. 미국 거래일 2,012개가 정확히 맞아야 한다. 비어 있는 가격, 0 이하의 가격, 중복 날짜는 오류로 처리한다.

## 3. 원본에 맞는 명령 하나 선택

### 원본 파일이 일치할 때

`matches reference = True`이면 아래 명령을 쓴다. 동일 원본을 다른 위치에 보관했다면 경로만 바꾼다.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe pension_holdout.py run data/local/step07/download-5c385c39f333/prices.csv --check
```

```bash
# macOS 또는 Linux
.venv/bin/python pension_holdout.py run data/local/step07/download-5c385c39f333/prices.csv --check
```

기대하는 출력은 다음과 같다.

```text
OK holdout | weeks=417 | usable=39 | independent CAGR checks=20 | data/local/step07/holdout-5c385c39f333
OK published holdout aggregates match
```

`usable`은 주 검정에 사용한 급락 주 수다. 원화 평가가 가능한 주간 구간 전체는 407개다. `--check`는 [검정 집계](07_results.json)와 [비용별 정책 성과](07_policies.csv)까지 대조한다. 비용 차감 후 연복리수익률 20개와 주 검정의 관측 수·평균 손실 차이는 별도 구현으로 검산한다.

### 내려받은 파일의 해시가 다를 때

공급사의 수정종가 개정이나 파일 표현 차이로 `matches reference = False`일 수 있다. 이때는 아래 예시의 `실제식별자`를 2번에서 받은 값으로 바꾼다. 이 실행은 다른 버전의 가격으로 결과가 얼마나 달라지는지 확인하는 용도다.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe pension_holdout.py run data/local/step07/download-실제식별자/prices.csv --alternate
```

```bash
# macOS 또는 Linux
.venv/bin/python pension_holdout.py run data/local/step07/download-실제식별자/prices.csv --alternate
```

새 원본도 개발 경계와 환율, 거래일·가격 검사를 유지한다. 처음 결과를 대체하지 않도록 `alternate_holdout-실제식별자` 아래에 별도로 저장한다. 같은 출력 폴더에 다른 값이 있으면 덮어쓰지 않는다. 기존 결과를 보존하고 가격 버전과 패키지를 먼저 확인한다.

## 4. 결과 파일 읽기

| 위치 | 내용 |
|---|---|
| [07_inputs.json](07_inputs.json) | 가격·환율·개발 경계의 SHA-256, 조회 범위, 달력과 결측일 |
| [07_results.json](07_results.json) | coverage는 표본, rq1은 수익 분해, rq2는 주 검정, comparisons는 자산 비교, sensitivity는 민감도, rq3는 정책 비교, exploratory는 사후 교차 집계 |
| [07_policies.csv](07_policies.csv) | 5개 정책 × 편도 비용 4개. 연복리, 최대낙폭, 월 ES90, 연간 회전율은 소수 단위이며 100을 곱하면 %다. max_gap_pp는 %p다. |
| 로컬 sessions.csv, weekly.csv, monthly.csv, weekly_common.csv | 전체 거래일, 예정 주·월 수익률과 같은 주 마지막 공통일 대안 |
| 로컬 weekly_effects.csv, leave_one_event.csv, ledger_base.csv | 날짜별 효과, 위기 하나씩 제외한 값, 편도 비용 5bp에서 정책별 원화·달러 장부 |

계정 100억 원에서 1bp는 100만 원이다. JSON의 `_bp`는 bp, `_pp`는 %p, `_pct`는 %다. rq3의 구간은 소수 단위다. 수익률과 날짜별 손익, 매매 장부는 `data/local/`에 남긴다.

## 5. 어떤 수치를 검산하나?

주간 경계는 개발 표본에서 산출한 전체 정밀도의 값을 사용한다. 검증 표본에는 분위수 계산을 적용하지 않는다. 첫 주 수익률은 2017-12-29 종가를 기준으로 계산한다. 마지막 완결 주인 2025-12-26 이후 날짜도 월간 계산과 잔고 평가에는 포함한다. 원화 평가일의 환율이 없으면 그 날짜를 공유하는 양쪽 구간을 제외한다.

[별도 검산 코드](../../pension_crosscheck.py)는 ISO 주차로 분리하고 원화 가치 배율에서 직접 손실을 계산한다. 연복리 검산에서는 거래일을 달력에서 다시 찾고 거래비용을 이분법으로 구한다. 신뢰구간과 p값의 재현은 [주 검정 코드](../../pension_protocol.py)에서 같은 시드로 처리한다. 동일 자료로 다시 계산한 값은 독립된 추가 표본으로 세지 않는다.
