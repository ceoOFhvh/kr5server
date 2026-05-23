def task_payload(**overrides):
    payload = {
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты",
        "status": "todo",
        "priority": 4,
    }
    payload.update(overrides)
    return payload


def test_create_task_success(client, user_headers):
    response = client.post("/tasks", json=task_payload(), headers=user_headers)

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты",
        "status": "todo",
        "priority": 4,
        "owner_id": 10,
    }


def test_create_task_returns_422_for_short_title(client, user_headers):
    response = client.post("/tasks", json=task_payload(title="ab"), headers=user_headers)

    assert response.status_code == 422


def test_tasks_return_401_without_user_header(client):
    response = client.get("/tasks")

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    client.post("/tasks", json=task_payload(title="Task owner 10"), headers={"X-User-Id": "10"})
    client.post("/tasks", json=task_payload(title="Task owner 20"), headers={"X-User-Id": "20"})

    response = client.get("/tasks", headers={"X-User-Id": "10"})

    assert response.status_code == 200
    assert [task["title"] for task in response.json()] == ["Task owner 10"]


def test_filter_tasks_by_status_and_min_priority(client, user_headers):
    client.post("/tasks", json=task_payload(title="Low todo", priority=2), headers=user_headers)
    client.post("/tasks", json=task_payload(title="High todo", priority=5), headers=user_headers)
    client.post(
        "/tasks",
        json=task_payload(title="Done task", status="done", priority=5),
        headers=user_headers,
    )

    response = client.get("/tasks?status=todo&min_priority=4", headers=user_headers)

    assert response.status_code == 200
    assert [task["title"] for task in response.json()] == ["High todo"]


def test_update_task_status_success(client, user_headers):
    created = client.post("/tasks", json=task_payload(), headers=user_headers).json()

    response = client.patch(
        f"/tasks/{created['id']}/status",
        json={"status": "done"},
        headers=user_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_or_missing_task_returns_404(client):
    created = client.post("/tasks", json=task_payload(), headers={"X-User-Id": "10"}).json()

    foreign_response = client.get(f"/tasks/{created['id']}", headers={"X-User-Id": "20"})
    missing_response = client.get("/tasks/999", headers={"X-User-Id": "10"})

    assert foreign_response.status_code == 404
    assert missing_response.status_code == 404


def test_delete_task_success(client, user_headers):
    created = client.post("/tasks", json=task_payload(), headers=user_headers).json()

    delete_response = client.delete(f"/tasks/{created['id']}", headers=user_headers)
    get_response = client.get(f"/tasks/{created['id']}", headers=user_headers)

    assert delete_response.status_code == 204
    assert delete_response.content == b""
    assert get_response.status_code == 404
