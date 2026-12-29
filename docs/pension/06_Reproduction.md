# 6. 개발 구간의 손실 검정과 리밸런싱 백테스트

[분석 계획](05_Analysis_Plan.md) · [입력 확보](04_Reproduction.md) · [분석 코드](../../pension_development.py) · [독립 검산](../../pension_crosscheck.py) · [자동 테스트](../../tests/test_pension_development.py)

이 단계는 2008-03-31부터 2017-12-29까지의 원화 평가에 한정한다. ETF 가격과 일별 장부는 `data/local/`에만 둔다. [보고서](06_Development.md), [급락 기준](06_calibration.json), [집계 결과](06_results.json)와 [정책별 성과](06_policies.csv)를 공개한다. 저장소 최상위에서 `python pension_exhibit.py`를 실행하면 실제 시세 없이도 집계표와 그래프의 일치 여부를 확인할 수 있다.

## 1. 처음 실행한다면

[저장소 첫 화면의 설치 절차](../../README.md)대로 Python 3.12와 패키지를 준비한다. 저장소 최상위에서 운영체제에 맞는 명령만 실행한다. 이 절차로 공개 환율과 거래일 및 합성 입력의 오류 처리를 확인할 수 있다.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe pension_data.py verify
.\.venv\Scripts\python.exe pension_evaluation.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

```bash
# macOS 또는 Linux
.venv/bin/python pension_data.py verify
.venv/bin/python pension_evaluation.py
.venv/bin/python -m unittest discover -s tests -v
```

테스트는 온라인 호출을 모의 처리한다. 실제 자료 분석에는 사용 권한이 있는 ETF 수정종가가 필요하다. 합성 예제는 실증 결과로 사용할 수 없다.

## 2. 원본 폴더 선택

이미 `download-`로 시작하는 폴더에 prices.csv, panel.csv, manifest.json이 있으면 같은 원본을 재사용한다. 없다면 [자료 이용 조건](../../data/README.md)을 확인한 뒤 아래 명령으로 개발 자료를 받는다.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe pension_data.py inputs
```

```bash
# macOS 또는 Linux
.venv/bin/python pension_data.py inputs
```

`OK download` 줄에 나오는 경로에서 마지막 `/panel.csv`를 제외한 폴더를 쓴다. 출력된 식별자 12자리를 [4단계 원본 해시](04_3_checks.json)의 prices_sha256 앞 12자리와 대조한다. `4427c2b3f67e`이면 3번, 다른 값이면 4번으로 이동한다. 서로 다른 시점에 받은 종목별 가격을 섞지 않는다.

## 3. 원본이 일치하는 경우

```powershell
# Windows PowerShell
$source = "data/local/step04/download-4427c2b3f67e"
.\.venv\Scripts\python.exe pension_data.py rebalance $source
.\.venv\Scripts\python.exe pension_development.py $source
.\.venv\Scripts\python.exe pension_development.py $source --check
.\.venv\Scripts\python.exe pension_crosscheck.py data/local/step04/rebalance-4427c2b3f67e/sessions.csv
```

```bash
# macOS 또는 Linux
source_dir="data/local/step04/download-4427c2b3f67e"
.venv/bin/python pension_data.py rebalance "$source_dir"
.venv/bin/python pension_development.py "$source_dir"
.venv/bin/python pension_development.py "$source_dir" --check
.venv/bin/python pension_crosscheck.py data/local/step04/rebalance-4427c2b3f67e/sessions.csv
```

첫 실행은 원본·환율·달력·거래일과 입력 파일의 해시를 검증한다. 이어서 통계량과 재표집 구간을 계산하고 다섯 정책을 비용률 네 가지로 평가한다. `--check`를 붙인 재실행은 직전 로컬 결과 및 공개한 집계표와 대조한다. 출력 폴더에 다른 결과가 있으면 덮어쓰지 않는다. 기존 결과를 보존하고 원본과 실행 환경 차이를 확인한다.

마지막 명령은 별도 구현으로 급락 경계, 유효 주 수, 평균 손실 차이, 20개 연복리수익률을 다시 계산한다. 미국 주중 거래일을 ISO 주차별로 나누고, 자산별 원화 가치 배율에서 손실을 구한다. 거래비용은 이분법으로 풀고 보유 수량을 이월한다. 재표집 구간은 첫 분석 코드에서 계산한다.

성공하면 `OK previous local development aggregates match`와 `OK independent check`가 나온다. 결과는 `data/local/step06/development-4427c2b3f67e/`에서 확인한다.

## 4. 새로 받은 수정종가가 다른 경우

공급사에서 과거 가격을 수정할 수 있다. 원본 해시가 달라지면 기본 실행은 중지한다. 별도 개발 분석을 원할 때만 아래 `실제식별자`를 2번에서 확인한 값으로 바꾼다.

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe pension_development.py data/local/step04/download-실제식별자 --alternate
```

```bash
# macOS 또는 Linux
.venv/bin/python pension_development.py data/local/step04/download-실제식별자 --alternate
```

출처, 가격과 결합표, 환율, 거래일, 결측 검사를 유지한다. 결과는 `data/local/step06/alternate_development-실제식별자/`에 생성된다. 별도 실행본으로 원래의 검증용 경계를 대체하지 않는다. 3번의 독립 검산은 4단계에 기록된 원본 전용이다.

## 5. 결과 파일 읽는 순서

| 순서 | 파일 | 확인할 항목 |
|---|---|---|
| 1 | 06_calibration.json | 기간과 원본, 각 정의에서 산출한 개발 경계. usd_week_10은 후속 검증용 달러 주간 급락 기준 |
| 2 | 06_results.json | coverage는 관측 수, rq1은 원화 수익의 분해, rq2는 중기국채 보유로 감소한 손실, comparisons는 자산 비교 |
| 3 | 06_results.json | sensitivity에서 급락 정의와 블록 길이 영향을 확인한다. rq3의 intervals와 screen은 정책 차이와 사전 기준 충족 여부를 담는다. |
| 4 | 06_policies.csv | 거래비용별 연복리·최대낙폭·회복일·월 ES90·회전율·거래일·주식 비중 이탈을 대조한다. |
| 5 | weekly.csv, monthly.csv, weekly_common.csv | 시작일과 종료일, 원화 평가 가능 여부, 수익률과 주간 마지막 공통일 대안 |
| 6 | weekly_effects.csv, leave_one_event.csv | 급락·사건 표시, 날짜별 손실 차이와 각 위기를 하나씩 제외했을 때의 변화 |
| 7 | ledger_base.csv | 기본 비용의 일별 장부. 1달러에서 시작해 판단일과 다음 거래일, 원화 평가액과 비용을 기록한다. |

- `_bp`는 0.01% 단위다. 가상 100억 원 계정의 1bp는 100만 원이다. `_pp`는 %p, `_pct`는 %다. 월 ES90, 연복리, 최대낙폭, 연간 회전율과 정책별 구간은 100을 곱해 %로 읽는다.
- 평균 손실 감소가 양수이면 같은 달러 금액에서 중기국채를 둔 쪽의 원화 손실이 작다. 95% 구간이 0을 넘는지와 가상의 최소 개선액을 넘는지는 따로 본다. 표본이 부족하면 판정을 보류한다.
- 정책은 단순 보유, 분기 복원, 허용범위 전부·절반 복원과 비대칭 복원이다. 수익률과 함께 회전율, 꼬리손실, 주식 비중 이탈을 확인한다. 월말 점검 규칙은 월중 비중 한도를 보장하지 않는다.

기간마다 100억 원에서 출발하는 손실 비교와 보유량을 이월하는 백테스트는 별개다. 개발 표본은 이전 월간 예비분석과 겹친다. 여기서 얻은 검정 결과는 탐색으로 기록한다.
