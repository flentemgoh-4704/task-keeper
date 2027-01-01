from sqlalchemy.orm import Session, selectinload

from app.models import Tag, Task


def list_tasks(db: Session) -> list[Task]:
    # 응답 직렬화 때 태그를 할 일마다 따로 조회하지 않도록(N+1) 한 번에 가져옵니다.
    return db.query(Task).options(selectinload(Task.tags)).all()


def get_task(db: Session, task_id: int) -> Task | None:
    return db.query(Task).filter(Task.id == task_id).first()


def create_task(db: Session, title: str, tag_names: list[str]) -> Task:
    tags: list[Tag] = []
    # 같은 태그가 여러 번 들어와도 한 번만 연결합니다(입력 순서 유지).
    for name in dict.fromkeys(tag_names):
        tag = db.query(Tag).filter(Tag.name == name).first()
        if tag is None:
            tag = Tag(name=name)
            db.add(tag)
        tags.append(tag)

    task = Task(title=title, tags=tags)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task
