from fastapi.testclient import TestClient

from app.api import app

client = TestClient(app)


def test_health_remains_open(monkeypatch) -> None:
    monkeypatch.delenv("AUTO_WEB_SVC_API_KEY", raising=False)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_batch_run_rejects_missing_or_wrong_key(monkeypatch) -> None:
    monkeypatch.setenv("AUTO_WEB_SVC_API_KEY", "secret-key")

    missing = client.post("/batch/run", json={})
    assert missing.status_code == 401

    wrong = client.post("/batch/run", json={}, headers={"X-API-Key": "wrong"})
    assert wrong.status_code == 401


def test_batch_run_returns_503_when_unconfigured(monkeypatch) -> None:
    monkeypatch.delenv("AUTO_WEB_SVC_API_KEY", raising=False)
    response = client.post("/batch/run", json={}, headers={"X-API-Key": "secret-key"})
    assert response.status_code == 503