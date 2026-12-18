from storage import load_data, save_data


def success(**data):
    return {"ok": True, "data": data}


def failure(code, message):
    return {"ok": False, "error": {"code": code, "message": message}}


def find(records, record_id):
    return next((record for record in records if record["id"] == record_id), None)


def valid_text(value):
    return isinstance(value, str) and bool(value.strip())




def next_id(records, prefix):
    used = {record["id"] for record in records}
    number = 1
    while f"{prefix}-{number:03d}" in used:
        number += 1
    return f"{prefix}-{number:03d}"


def list_issues(project_id: str, status: str | None = None) -> dict:
    """프로젝트의 이슈 목록을 조회하며 상태를 선택해 필터링할 수 있다."""
    # TODO(Q1): 프로젝트를 확인하고 해당 프로젝트의 이슈를 상태 조건으로 필터링한다.
    data = load_data()

    project = find(data["projects"], project_id)

    if project is None:
        return failure("NOT_FOUND", "등록되지 않은 프로젝트 입니다.")

    if status is not None and status not in ("TODO", "IN_PROGRESS", "DONE"):
        return failure("INVALID_INPUT", "잘못된 상태입니다.")

    issues = [issue for issue in data["issues"] if issue["project_id"] == project_id]

    if status is not None:
        issues = [issue for issue in issues if issue["status"] == status]

    return success(issues=issues)
    raise NotImplementedError("list_issues 구현 필요")


def create_issue(project_id: str, title: str, priority: str) -> dict:
    """프로젝트에 TODO 이슈를 등록한다. 우선순위는 LOW, MEDIUM, HIGH다."""
    # TODO(Q2): 프로젝트·제목·우선순위를 확인하고 TODO 이슈 한 건을 저장한다.
    data = load_data()

    if find(data["projects"], project_id) is None:
        return failure("NOT_FOUND", "프로젝트를 찾을 수 없습니다.")

    if not valid_text(title):
        return failure("INVALID_INPUT", "빈 제목을 입력할 수 없습니다.")

    if priority not in ("LOW", "MEDIUM", "HIGH"):
        return failure("INVALID_INPUT", "유효하지 않은 우선순위입니다.")

    issues = {
        "id": next_id(data["issues"], "ISSUE"),
        "project_id": project_id,
        "title": title,
        "status": "TODO",
        "priority": priority
    }

    data["issues"].append(issues)
    save_data(data)

    return success(issue=issues)
    raise NotImplementedError("create_issue 구현 필요")


def update_issue_status(issue_id: str, new_status: str) -> dict:
    """이슈 상태를 TODO에서 IN_PROGRESS, IN_PROGRESS에서 DONE으로 진행한다."""
    # TODO(Q3): 순방향 인접 전이인지 검증하고 해당 이슈만 변경한다.

    data = load_data()
    issue = find(data["issues"], issue_id)

    if issue is None:
        return failure("NOT_FOUND", "이슈를 찾을 수 없습니다.")

    if new_status not in ("TODO", "IN_PROGRESS", "DONE"):
        return failure("INVALID_INPUT", "정의하지 않은 상태입니다.")

    # 현재 상태를 다시 요청하면 변경 없이 성공으로 처리한다.
    old_status = issue["status"]

    if old_status == new_status:
        return success(
            issue_id=issue_id,
            old_status=old_status,
            new_status=new_status
        )

    transitions = {
        "TODO": "IN_PROGRESS",
        "IN_PROGRESS": "DONE"
    }

    if transitions.get(old_status) != new_status:
        return failure("INVALID_TRANSITION", "허용되지 않는 상태 변경입니다.")

    issue["status"] = new_status
    save_data(data)

    return success(
        issue_id=issue_id,
        old_status=old_status,
        new_status=new_status
    )
    raise NotImplementedError("update_issue_status 구현 필요")


DOMAIN_TOOLS = (list_issues, create_issue, update_issue_status)


print(update_issue_status("ISSUE-001", "DONE"))