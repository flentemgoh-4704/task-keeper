import pytest
from sqlalchemy import event

from app.models import Tag, Task


@pytest.mark.parametrize("task_count", [1, 5, 50])
def test_list_tasks_query_count_is_constant(client, db_session, task_count):
    tags = [Tag(name="개인"), Tag(name="긴급")]
    db_session.add_all(
        Task(title=f"할 일 {i}", tags=list(tags)) for i in range(task_count)
    )
    db_session.commit()
    # 세션에 남은 객체가 태그 조회를 가리지 않도록 비웁니다.
    db_session.expunge_all()

    engine = db_session.get_bind()
    selects = []

    def record_select(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            selects.append(statement)

    event.listen(engine, "before_cursor_execute", record_select)
    try:
        res = client.get("/tasks")
    finally:
        event.remove(engine, "before_cursor_execute", record_select)

    assert res.status_code == 200
    body = res.json()
    assert len(body) == task_count
    assert all({t["name"] for t in task["tags"]} == {"개인", "긴급"} for task in body)
    # 할 일 목록 1번 + 태그 일괄 조회 1번 (500개 이하 기준, selectinload는 500개씩 묶어 조회)
    assert len(selects) == 2
