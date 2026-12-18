from storage import load_data, save_data


def success(**data):
    return {"ok": True, "data": data}


def failure(code, message):
    return {"ok": False, "error": {"code": code, "message": message}}


def find(records, record_id):
    return next((record for record in records if record["id"] == record_id), None)


def valid_text(value):
    return isinstance(value, str) and bool(value.strip())


def valid_amount(value):
    return type(value) is int and value >= 0


def next_id(records, prefix):
    used = {record["id"] for record in records}
    number = 1
    while f"{prefix}-{number:03d}" in used:
        number += 1
    return f"{prefix}-{number:03d}"


def get_company_budget(company_id: str) -> dict:
    """회사 이름과 가용 예산을 조회한다."""
    data = load_data()
    company = find(data["companies"], company_id)
    if company is None:
        return failure("NOT_FOUND", f"회사를 찾을 수 없습니다 : {company_id}")
    return success(
        company_id = company["id"],
        company_name = company["name"],
        available_budget = company["available_budget"],
        )


def calculate_budget(company_id: str, estimated_cost: int) -> dict:
    """예상 비용을 반영한 잔액과 집행 가능 여부를 계산한다."""
    if not valid_amount(estimated_cost):
        return failure("INVALID_INPUT", f"예상 비용이 올바르지 않습니다: {estimated_cost}")
    data = load_data()
    company = find(data["companies"], company_id)
    if company is None:
        return failure("NOT_FOUND", f"회사를 찾을 수 없습니다 : {company_id}")
    available_budget = company["available_budget"]
    remaining_budget = available_budget - estimated_cost
    return success(
        company_id = company["id"],
        company_name = company["name"],
        available_budget = available_budget,
        estimated_cost = estimated_cost,
        remaining_budget = remaining_budget,
        can_execute = remaining_budget >= 0,
    )



def create_task(company_id: str, title: str, priority: str) -> dict:
    """회사에 TODO 업무를 등록한다. 우선순위는 LOW, MEDIUM, HIGH다."""
    if not valid_text(title):
        return failure("INVALID_INPUT", f"업무 제목이 올바르지 않습니다: {title}")
    if priority not in ("LOW", "MEDIUM", "HIGH"):
        return failure("INVALID_INPUT", f"우선순위가 올바르지 않습니다: {priority}")
    data = load_data()
    company = find(data["companies"], company_id)
    if company is None:
        return failure("NOT_FOUND", f"회사를 찾을 수 없습니다 : {company_id}")
    
    task = {
        "id": next_id(data["tasks"], "TASK"),
        "company_id": company["id"],
        "title": title.strip(),
        "priority": priority,
        "status": "TODO",
    }
    data["tasks"].append(task)
    save_data(data)
    return success(
        task_id=task["id"],
        company_id=task["company_id"],
        title=task["title"],
        priority=task["priority"],
        status=task["status"],
    )


DOMAIN_TOOLS = (get_company_budget, calculate_budget, create_task)
