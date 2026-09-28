import sys
sys.path.append("/app")

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

MISSING_ID = "000000000000000000000000"


def create_task(title="Test task", description="Test description"):
    response = client.post(
        "/tasks",
        json={"title": title, "description": description}
    )

    assert response.status_code == 200

    return response.json()


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_metrics():
    client.get("/health")

    response = client.get("/metrics")

    assert response.status_code == 200
    assert 'handler="/health"' in response.text


def test_create_task():
    task = create_task("Write tests", "Cover the CRUD endpoints")

    assert task["title"] == "Write tests"
    assert task["description"] == "Cover the CRUD endpoints"
    assert "id" in task

    client.delete(f"/tasks/{task['id']}")


def test_create_task_missing_field():
    response = client.post("/tasks", json={"title": "No description"})

    assert response.status_code == 422


def test_list_tasks():
    task = create_task()

    response = client.get("/tasks")

    assert response.status_code == 200
    ids = [t["id"] for t in response.json()["tasks"]]
    assert task["id"] in ids

    client.delete(f"/tasks/{task['id']}")


def test_get_task():
    task = create_task()

    response = client.get(f"/tasks/{task['id']}")

    assert response.status_code == 200
    assert response.json() == task

    client.delete(f"/tasks/{task['id']}")


def test_update_task():
    task = create_task()

    response = client.put(
        f"/tasks/{task['id']}",
        json={"title": "Updated", "description": "Updated description"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": task["id"],
        "title": "Updated",
        "description": "Updated description"
    }

    client.delete(f"/tasks/{task['id']}")


def test_delete_task():
    task = create_task()

    response = client.delete(f"/tasks/{task['id']}")

    assert response.status_code == 200
    assert response.json()["task_id"] == task["id"]
    assert client.get(f"/tasks/{task['id']}").status_code == 404


def test_missing_task_returns_404():
    body = {"title": "x", "description": "x"}

    assert client.get(f"/tasks/{MISSING_ID}").status_code == 404
    assert client.put(f"/tasks/{MISSING_ID}", json=body).status_code == 404
    assert client.delete(f"/tasks/{MISSING_ID}").status_code == 404


def test_invalid_task_id_returns_400():
    body = {"title": "x", "description": "x"}

    assert client.get("/tasks/abc").status_code == 400
    assert client.put("/tasks/abc", json=body).status_code == 400
    assert client.delete("/tasks/abc").status_code == 400
