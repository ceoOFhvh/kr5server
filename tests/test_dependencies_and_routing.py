def create_task(client, headers, title, status="todo", priority=3):
    response = client.post(
        "/tasks",
        json={
            "title": title,
            "description": None,
            "status": status,
            "priority": priority,
        },
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()


def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_users_me_without_user_id_returns_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_gets_403_for_admin_stats(client, user_headers):
    response = client.get("/admin/stats", headers=user_headers)

    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client, admin_headers):
    create_task(client, {"X-User-Id": "10"}, "First task", status="todo")
    create_task(client, {"X-User-Id": "20"}, "Second task", status="done")
    create_task(client, {"X-User-Id": "20"}, "Third task", status="in_progress")

    response = client.get("/admin/stats", headers=admin_headers)

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 1, "done": 1},
    }


def test_regular_user_cannot_delete_foreign_task(client):
    created = create_task(client, {"X-User-Id": "10"}, "Owner task")

    response = client.delete(f"/tasks/{created['id']}", headers={"X-User-Id": "20"})

    assert response.status_code == 404


def test_admin_can_delete_foreign_task(client, admin_headers):
    created = create_task(client, {"X-User-Id": "10"}, "Owner task")

    delete_response = client.delete(f"/admin/tasks/{created['id']}", headers=admin_headers)
    stats_response = client.get("/admin/stats", headers=admin_headers)

    assert delete_response.status_code == 204
    assert stats_response.json()["total_tasks"] == 0


def test_openapi_routes_are_grouped_by_tags(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert paths["/tasks"]["get"]["tags"] == ["tasks"]
    assert paths["/users/me"]["get"]["tags"] == ["users"]
    assert paths["/admin/stats"]["get"]["tags"] == ["admin"]
