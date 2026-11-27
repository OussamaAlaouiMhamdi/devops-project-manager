from fastapi.testclient import TestClient


def test_health_and_home_page(client: TestClient):
    health_res = client.get("/health")
    assert health_res.status_code == 200
    body = health_res.json()
    assert body["status"] == "healthy"
    assert body["database"] == "connected"

    home_res = client.get("/")
    assert home_res.status_code == 200
    assert "New Project" in home_res.text


def test_project_crud_and_status_filter(client: TestClient):
    create_res = client.post(
        "/api/projects",
        json={
            "name": "CI/CD Automation",
            "description": "GitHub Actions pipeline",
            "status": "planned",
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    project_id = created["id"]
    assert created["name"] == "CI/CD Automation"
    assert created["status"] == "planned"
    assert created["tasks"] == []

    list_res = client.get("/api/projects")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    filtered_res = client.get("/api/projects", params={"status": "done"})
    assert filtered_res.status_code == 200
    assert filtered_res.json() == []

    patch_res = client.patch(
        f"/api/projects/{project_id}",
        json={"status": "in_progress"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "in_progress"

    delete_res = client.delete(f"/api/projects/{project_id}")
    assert delete_res.status_code == 204

    missing_res = client.get(f"/api/projects/{project_id}")
    assert missing_res.status_code == 404


def test_task_crud_and_missing_parent(client: TestClient):
    orphan_res = client.post(
        "/api/projects/9999/tasks",
        json={"title": "Should fail"},
    )
    assert orphan_res.status_code == 404

    proj_res = client.post(
        "/api/projects",
        json={"name": "Docker Setup", "status": "in_progress"},
    )
    assert proj_res.status_code == 201
    project_id = proj_res.json()["id"]

    task_res = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Build Dockerfile"},
    )
    assert task_res.status_code == 201
    task = task_res.json()
    task_id = task["id"]
    assert task["is_completed"] is False

    tasks_list = client.get(f"/api/projects/{project_id}/tasks")
    assert tasks_list.status_code == 200
    assert len(tasks_list.json()) == 1

    patch_task = client.patch(
        f"/api/tasks/{task_id}",
        json={"is_completed": True},
    )
    assert patch_task.status_code == 200
    assert patch_task.json()["is_completed"] is True

    del_task = client.delete(f"/api/tasks/{task_id}")
    assert del_task.status_code == 204

    del_proj = client.delete(f"/api/projects/{project_id}")
    assert del_proj.status_code == 204


def test_validation_error_on_invalid_project(client: TestClient):
    bad_res = client.post(
        "/api/projects",
        json={"name": "", "status": "not_a_real_status"},
    )
    assert bad_res.status_code == 422
