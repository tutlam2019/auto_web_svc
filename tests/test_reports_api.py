import json
from fastapi.testclient import TestClient

import app.api as api_module
from app.api import app

client = TestClient(app)


def test_latest_report_404_when_missing(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("AUTO_WEB_SVC_API_KEY", "secret-key")
    monkeypatch.setattr(api_module, "DEFAULT_REPORT_PATH", tmp_path / "missing.json")

    response = client.get("/reports/latest", headers={"X-API-Key": "secret-key"})
    assert response.status_code == 404


def test_latest_report_returns_json(monkeypatch, tmp_path) -> None:
    report_file = tmp_path / "last_run.json"
    payload = {"ran_at": "2026-12-23T00:00:00+00:00", "inbox": {"processed": 1, "failed": 0}}
    report_file.write_text(json.dumps(payload), encoding="utf-8")

    monkeypatch.setenv("AUTO_WEB_SVC_API_KEY", "secret-key")
    monkeypatch.setattr(api_module, "DEFAULT_REPORT_PATH", report_file)

    response = client.get("/reports/latest", headers={"X-API-Key": "secret-key"})
    assert response.status_code == 200
    assert response.json() == payload