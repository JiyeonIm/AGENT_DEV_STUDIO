# DEV STUDIO [V1] Tool Agent

이슈를 조회하고 새 이슈를 등록합니다. 진행 순서에 맞게 상태를 변경합니다.

## 실습 순서

| 단계 | 과제 | 관련 파일 |
| --- | --- | --- |
| Q1 | 실습 환경 설정과 초기 데이터 확인 | requirements.txt, storage.py |
| Q2 | list_issues() : 이슈 목록 조회하기 | tools.py |
| Q3 | create_issue() : 이슈 등록하기 | tools.py |
| Q4 | update_issue_status() : 이슈 상태 변경하기 | tools.py |
| Q5 | LangGraph로 모델과 도구 연결하기 | agent.py, tools.py |
| Q6 | [V1] 테스트 및 제출 | EVALUATION.md |

## 실습 환경 준비

VS Code에서 프로젝트 폴더를 열고 최상위 폴더에 `.gitignore`를 만드세요. 가상환경, API 키 파일, 실행 캐시, 개인별 작업 데이터를 Git에서 제외합니다.

```gitignore
.venv/
.env
__pycache__/
data/state.json
```

Python 3.14 환경에서 PowerShell을 열고 다음 명령을 실행하세요. 수업에서 버전을 고정한 설치 파일을 받았다면 `requirements.txt` 대신 해당 파일을 사용하세요.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python storage.py
```

### API 키 설정

`main.py`와 같은 폴더에서 `.env.example`을 복사해 `.env`를 만드세요. 이미 `.env`가 있으면 이 단계는 건너뛰세요.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

`.env`를 열고 등호 뒤에 발급받은 키를 입력한 뒤 저장하세요.

```dotenv
OPENAI_API_KEY=발급받은_API_키
```

V1부터 V4까지 같은 `.env`를 사용합니다. 새 터미널에서는 가상환경만 다시 활성화하세요. 기존 환경변수와 값이 다르면 환경변수를 우선 사용합니다. 실제 키는 `.env.example`에 적지 마세요.

## 초기 데이터 확인

`초기 데이터로 복원했습니다.`라는 메시지가 나오면 `data/state.json`을 열어 아래 값과 비교하세요.

| 구분 | 내용 |
|---|---|
| 프로젝트 | `PROJ-001` 학습 관리 서비스 |
| 이슈 | `ISSUE-001` 로그인 요구사항(TODO, HIGH), `ISSUE-002` 출석 화면(IN_PROGRESS, MEDIUM), `ISSUE-003` 초기 화면(DONE, LOW) |

이슈 상태는 `TODO` → `IN_PROGRESS` → `DONE` 순서로 진행합니다. 우선순위는 `LOW`, `MEDIUM`, `HIGH`입니다.

`data/initial.json`은 원본입니다. 작업 중에는 `data/state.json`을 읽고, 이 파일이 없을 때만 원본을 읽습니다. **`python storage.py`를 다시 실행하면 변경한 내용이 사라집니다.**

두 프로그램에서 동시에 저장하면 한쪽의 변경 내용을 덮어쓸 수 있습니다. V1은 한 번에 한 터미널에서만 실행하세요.

## 다음 단계

`tools.py`의 함수 세 개(Q2~Q4)와 `agent.py`의 그래프(Q5)를 완성한 뒤 `python main.py`를 실행하세요. 그전에는 `NotImplementedError`가 발생할 수 있습니다. `main.py`, `storage.py`, `data/initial.json`은 수정하지 마세요.

성공하면 `ok=True`와 `data`를 반환하세요. 실패하면 `ok=False`로 설정하고 `error`에 오류 코드와 메시지를 넣으세요.

`EVALUATION.md`의 사례를 확인한 뒤 `v1` 브랜치에서 PR을 제출하세요.
