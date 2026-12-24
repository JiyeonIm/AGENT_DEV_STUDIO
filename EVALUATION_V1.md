# DEV STUDIO 평가

초기값. PROJ-001 학습 관리 서비스에 ISSUE-001 로그인 요구사항(TODO, HIGH), ISSUE-002 출석 화면(IN_PROGRESS, MEDIUM), ISSUE-003 초기 화면(DONE, LOW)이 있다. 상태는 TODO → IN_PROGRESS → DONE 순서로 진행한다.

| 사례 | 퀘스트 | 도구와 입력 | 기대 결과 |
|---|---|---|---|
| D-N1 | Q1 | list_issues(PROJ-001) | ISSUE-001·002·003 |
| D-N2 | Q1 | list_issues(PROJ-001, IN_PROGRESS) | ISSUE-002만 반환 |
| D-N3 | Q2 | create_issue(PROJ-001, 오류 메시지 수정, HIGH) | 새 ID, TODO 이슈 한 건 추가 |
| D-N4 | Q3 | update_issue_status(ISSUE-001, IN_PROGRESS) | 해당 이슈만 TODO → IN_PROGRESS |
| D-N5 | Q3 | update_issue_status(ISSUE-002, DONE) | 해당 이슈만 IN_PROGRESS → DONE |
| D-E1 | Q2 | create_issue(PROJ-999, 오류 메시지 수정, HIGH) | NOT_FOUND, 이슈 3건 유지 |
| D-E2 | Q3 | update_issue_status(ISSUE-001, CANCELLED) | INVALID_INPUT, TODO 유지 |
| D-E3 | Q3 | update_issue_status(ISSUE-001, DONE) | INVALID_TRANSITION, TODO 유지 |

## 도구 동작 명세

| 도구와 입력 | 성공 출력 | 실패 조건과 상태 변경 |
|---|---|---|
| `list_issues(project_id, status=None)` | 이슈 ID·제목·상태·우선순위 목록 | 없는 프로젝트는 `NOT_FOUND`, 허용 목록 밖 상태는 `INVALID_INPUT`. 일치 이슈가 없으면 빈 목록. 읽기 전용 |
| `create_issue(project_id, title, priority)` | 새 이슈 ID·프로젝트 ID·제목·우선순위·초기 상태 `TODO` | 없는 프로젝트는 `NOT_FOUND`, 빈 제목 또는 허용 목록 밖 우선순위는 `INVALID_INPUT`. 성공 시 기존 ID와 겹치지 않는 이슈 한 건 추가 |
| `update_issue_status(issue_id, new_status)` | 이슈 ID·이전 상태·새 상태 | 없는 이슈는 `NOT_FOUND`, 미정의 상태는 `INVALID_INPUT`, 건너뛰기·역행은 `INVALID_TRANSITION`으로 처리하는 안. 성공 시 해당 이슈 상태만 변경 |

초안 값. 우선순위는 `LOW`, `MEDIUM`, `HIGH`. 상태는 `TODO`, `IN_PROGRESS`, `DONE`. 같은 상태 요청은 성공·변경 없음으로 처리하는 안이다.

## Q4 통합 확인

위 사례를 자연어 요청으로 다시 실행해 모델의 도구 선택, 도구 실행 후 모델 재호출, 최종 응답과 종료를 확인한다. 변경 사례는 초기 상태로 복원한 뒤 실행한다.
