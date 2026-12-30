# 4단계 재현 안내서

[처음 설치하기](../../README.md) · [데이터 명세서](../../data/README.md) · [점검 보고서](04_Pension_Data_Audit.md) · [기준 JSON](04_coverage.json)

이 단계의 목표는 한국 연기금 해외자산 계정의 원화 손익을 비교할 수 있는 날짜를 확인하고, 같은 날의 ETF 가격과 환율을 결합하는 일이다. 수익률·급락일·투자 비중·전략 성과는 이 단계에서 산출하지 않는다.

RQ1·2는 [공통일 자료](04_2_Inputs.md), RQ3은 [전체 거래일과 다음 종가 일정](04_3_Rebalancing.md)을 사용한다. 동일한 download 폴더에서 두 형식을 생성한다.

## 1. 먼저 실행할 명령 두 개

저장소 최상위에서 [README의 설치 순서](../../README.md)를 따른다. 이후 예시의 `python`은 설치에 사용한 가상환경의 파이썬이다. 가상환경을 활성화하지 않았다면 Windows에서는 `.\.venv\Scripts\python.exe`, macOS·Linux에서는 `.venv/bin/python`으로 바꾼다.

```bash
python pension_data.py verify
python pension_data.py demo
```

1. **verify**는 전·후반 환율 원본의 SHA-256을 확인하고 2009년 12월 중복값을 대조한다. XNYS 거래일로 정렬한 뒤 일별 표와 평가일 표를 다시 계산한다. 기존 점검 기록의 구간 수·결측일과 공개 CSV 3개의 내용을 대조한다. 파일을 수정하지 않는다.
2. **demo**는 이 점검을 다시 수행하고 내장 합성 ETF 가격을 실제 환율과 결합한다. `data/local/step04/demo/panel.csv`에서 2,458행과 source가 demo인지 확인한다. `manifest.json`의 synthetic_etf는 true여야 한다.

구간 수를 검산하려면 [평가일 CSV](../../data/processed/endpoints.csv)에서 frequency가 weekly인 행만 선택한다. exact_pair가 True인 행은 496개, common_pair가 True인 행은 508개다. monthly로 바꾸면 각각 115개와 117개다. 이 숫자는 자산 성과나 급락 발생 횟수를 뜻하지 않는다.

## 2. 실제 가격으로 세 질문의 입력 만들기

### 처음 받는 경우

시세 제공처의 이용 조건과 권한을 확인한 뒤 `python pension_data.py inputs`를 한 번 실행한다. `OK download`에는 원본 폴더의 panel.csv 경로가, `OK inputs`에는 질문 1·2의 입력 폴더가 표시된다. 질문 3에는 **원본 폴더**가 필요하다.

### 보유 자료 재사용

아래 두 명령의 폴더명은 한 실행본의 예시다. 자신의 `download-` 폴더명으로 바꾼다. 처음 받는 절차에서 `OK inputs`까지 확인했다면 두 번째 명령만 실행한다.

```bash
python pension_data.py inputs data/local/step04/download-4427c2b3f67e
python pension_data.py rebalance data/local/step04/download-4427c2b3f67e
```

| 폴더 | 파일 | 검증 기준 |
|---|---|---|
| download-… | prices.csv, panel.csv, manifest.json | 세 파일이 한 번의 다운로드에서 생성됨 |
| inputs-… | daily.csv, weekly_pairs.csv, monthly_pairs.csv, checks.json | 2,435일·496주·115개월 |
| rebalance-… | sessions.csv, review_calendar.csv, checks.json | 미국 거래일 2,458일, 월말 점검 116회, 그중 분기말 38회 |

두 결과 폴더의 식별자 12자와 checks.json의 source_manifest가 일치하는지 확인한다. 이 작업은 자료 준비까지만 수행한다.

### 별도 점검이 필요한 경우

아래 명령은 선택 사항이다. `build`는 보유 CSV를 결합하는 기능이며 `inputs`와 `rebalance`에 필요한 다운로드 폴더를 만들지 않는다. 실제 가격이 없는 환경에서는 위 두 명령만으로 공개 자료를 점검할 수 있다.

| 목적 | 명령 | 네트워크 | 입력 또는 결과 |
|---|---|---|---|
| 공개 표를 새 폴더에 복원 | rebuild | 불필요 | 환율 2개 → 공개 표 3개 |
| 권한이 있는 경로에서 신규 가격 요청 | download | 필요 | ETF 5종목 → 가격·환율 결합표 |
| 갖고 있는 한 파일로 결합 | build | 불필요 | 수정종가 CSV 1개 → 결합표 |
| 당시 입력과 완전히 같은지 확인 | archive | 불필요 | 당시 ETF CSV 2개 → 기준 JSON과 비교 |

### A. 공개 표를 다시 만들기

```bash
python pension_data.py rebuild
```

`data/local/step04/rebuilt/`에 fx_daily.csv, endpoints.csv, synthetic_etf.csv가 생성된다. 원본과 기준 JSON을 먼저 대조한다. 공개 전처리 파일을 지우거나 고칠 필요가 없다.

### B. ETF 가격을 새로 요청하기

```bash
python pension_data.py download
```

yfinance로 2008-03-31 이상, 2018-01-01 미만의 일별 Adj Close를 요청한다. ETF 다섯 종목의 날짜와 값이 유효해야 결과를 저장한다. 환율은 공개한 두 파일을 쓴다. 개인별 사용 권한과 [제공처 조건](https://help.yahoo.com/kb/account/SLN2310.html)을 확인한다. 접속 제한이 있으면 허가받은 CSV를 사용하는 C로 진행한다.

성공 시 `data/local/step04/download-해시앞12자리/`에 prices.csv, panel.csv, manifest.json이 생긴다. 실제 폴더명은 명령이 출력한다. 새로 받은 단일 시점의 수정가격은 과거에 따로 확보한 두 시점의 가격과 소수점 단위에서 달라질 수 있다. 온라인 요청에 실패할 때 합성값으로 자동 전환하지 않는다.

### C. 보유한 수정종가 CSV로 결합하기

1. 저장소 안에 `data/local/input` 폴더를 만들고 사용 권한이 있는 가격 파일을 `prices.csv`로 저장한다. 폴더 생성은 파일 탐색기에서도 가능하다.
2. [예제의 헤더와 날짜 형식](../../data/examples/synthetic_etf.csv)을 확인한다. 첫 열은 Date, 나머지는 ACWI, AGG, IEF, GLD, BIL이다. 가격 열 순서는 달라도 된다. 별도 거래량 열, 통화기호 또는 천 단위 구분기호는 제거한다.
3. 미국 거래일 2,458행을 오름차순으로 담는다. 종목별 시세를 따로 받았다면 같은 날짜를 기준으로 가로로 합친다. 일반 종가와 수정종가를 섞지 않는다.

```bash
python pension_data.py build data/local/input/prices.csv
```

`data/local/step04/build-해시앞12자리/`에 panel.csv와 manifest.json이 생성된다. B에서 받은 prices.csv 경로를 직접 넣어도 된다. 두 경로의 결과를 비교할 때 source 열은 각각 download와 build다. 내장 합성 예제를 이 명령에 넣으면 오류가 발생한다.

### D. 기존 연구에서 사용한 원본 파일이 모두 있을 때

당시 파일을 보유한 사람만 실행할 수 있다. 전반 etf.csv와 후반 prices.csv를 각각 `data/local/original/early`와 `data/local/original/late`에 두었다고 가정한다.

```bash
python pension_data.py archive data/local/original/early/etf.csv data/local/original/late/prices.csv
```

환율 파일은 저장소에서 읽는다. 네 파일의 해시와 2009년 12월 중복 구간의 상대차를 포함한 검증 기록 전체가 일치해야 `OK archive`가 나온다. 최초 분석자가 쓴 두 입력본은 시세 재배포 제한으로 저장소에 없다. 새로 받은 파일 한 개로는 이 확인을 대체할 수 없다.

## 3. 결과를 확인하고 다시 실행하기

```bash
python -m pip check
python -m unittest discover -s tests -v
```

의존성 충돌이 없고 테스트 요약이 `OK`여야 한다. 테스트는 온라인 호출을 모의 처리한다. [5단계 분석 계획](05_Analysis_Plan.md)은 당시의 검증 기준을 기록한다. 현재 테스트는 최종 연구에 필요한 항목을 대상으로 실행한다. 온라인 연결 상태는 별도로 확인한다.

- **재실행**　동일한 출력이 존재하면 내용을 대조한 뒤 그대로 둔다. 파일이 사라졌거나 수정됐다면 내용을 확인하고 그 실행 폴더를 다른 이름으로 백업한 후 다시 실행한다.
- **경로 구분**　개인별 실제 시세와 파생 파일은 `data/local/`에만 보관한다. Git 상태에 해당 파일이 포함되지 않아야 한다. 예비연구의 실행 코드는 [이전 연구 보관 브랜치](https://github.com/Bang98-lab/macro-regime-asset-allocation/tree/archive/previous-research)에서 확인할 수 있다.
- **버전 기록**　기본 설치는 [requirements.txt](../../requirements.txt)를 사용한다. [requirements-lock.txt](../../requirements-lock.txt)는 검증한 Linux·Python 3.12 환경에서 직접·간접 의존성을 기록한 목록이다. 같은 조합을 재설치하려면 별도 가상환경에서 `python -m pip install -r requirements-lock.txt`를 사용한다.

## 4. 자주 발생하는 문제

| 증상 | 확인할 사항 |
|---|---|
| py 또는 python3.12를 찾을 수 없음 | Python 3.12 설치와 실행 경로를 확인하고 터미널을 다시 연다. Windows에서 python이 3.12라면 `python -m venv .venv`도 가능하다. |
| No module named 또는 테스트 0개 | README와 tests가 있는 폴더인지 확인한다. 설치와 실행에 같은 가상환경의 파이썬을 사용한다. |
| Changed snapshot 또는 Rebuilt data differ | Git 변경 내역과 CSV 줄바꿈을 확인한다. 원본을 엑셀로 다시 저장하면 자릿수와 날짜가 달라질 수 있다. 수정본은 따로 두고 새 복제본에서 verify를 실행한다. |
| Expected a real ETF download directory 또는 manifest.json 없음 | inputs-, build-, demo 폴더 대신 원본 download- 폴더를 지정한다. |
| ETF download failed 또는 요청 제한 | 원자료 접속 상태와 사용 권한을 확인한다. 합성 예제는 demo, 보유 파일은 build를 쓴다. |
| ETF dates or prices incomplete | 휴장일, 누락 종목, 결측과 시작·종료 경계를 확인한다. 가격을 임의로 채우지 않는다. |
| Unexpected columns 또는 First column must be Date | 첫 열과 다섯 종목 헤더, CSV 구분자와 중복 열을 확인한다. |
| Not the original two snapshots | 신규 수집본의 바이트 차이를 조사한다. 새 가격 한 벌에는 build를 사용한다. |

## 5. 다음 변경을 공개하기 전 점검표

- [ ] 데이터 출처, 이용 조건, 단위, 기간과 실제·합성 구분을 갱신했다.
- [ ] 새 폴더에서 README 순서대로 실행했고 예상 결과·파일 위치와 대조했다.
- [ ] 입력을 바꾸면 생성 파일과 해시가 함께 바뀌는지 확인했다. 기준 변경 사유를 기록했다.
- [ ] 기존 검증 기록과 새 분석을 구분하고, 개발 기간 이후의 자료는 승인된 연구 단계에서만 사용했다.
- [ ] 테스트와 문서 링크를 확인하고 `git diff --cached --stat`에서 원시 ETF 시세, 개인 파일, 키가 빠졌는지 확인했다.
- [ ] 커밋 후 GitHub 기본 브랜치의 실행 명령과 파일이 검증한 버전과 일치하는지 확인했다.
