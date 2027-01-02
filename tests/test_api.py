from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_create_list_delete():
    created = client.post("/tasks", json={"title": "  write report  "})
    assert created.status_code == 201
    task = created.json()
    assert task["title"] == "write report"
    assert task in client.get("/tasks").json()
    assert client.delete(f"/tasks/{task['id']}").status_code == 204
    assert task not in client.get("/tasks").json()


def test_empty_title_is_rejected():
    assert client.post("/tasks", json={"title": "   "}).status_code == 422


def test_delete_unknown_task():
    assert client.delete("/tasks/999").status_code == 404


def test_metrics_count_requests():
    client.get("/health")
    assert 'path="/health",status="200"' in client.get("/metrics").text
