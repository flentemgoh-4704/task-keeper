def test_create_task_with_duplicate_new_tags(client):
    res = client.post("/tasks", json={"title": "장보기", "tags": ["개인", "쇼핑", "개인"]})

    assert res.status_code == 201
    assert sorted(t["name"] for t in res.json()["tags"]) == ["개인", "쇼핑"]


def test_create_task_with_duplicate_existing_tag(client):
    first = client.post("/tasks", json={"title": "첫 할 일", "tags": ["개인"]})
    assert first.status_code == 201

    res = client.post("/tasks", json={"title": "둘째 할 일", "tags": ["개인", "개인"]})

    assert res.status_code == 201
    # 이미 있는 태그를 새로 만들지 않고 한 번만 연결합니다.
    assert res.json()["tags"] == first.json()["tags"]
