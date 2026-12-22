from fastapi.testclient import TestClient
from app.api import app
from app.jobs import ProbeResult


def test_health() -> None:
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_probe_endpoint_uses_runner(monkeypatch) -> None:
    def fake_probe(url: str, timeout_s: float, retries: int) -> ProbeResult:
        return ProbeResult(
            ok=True,
            attempts=1,
            status_code=200,
            latency_ms=12.3,
            checked_at="2026-12-22T00:00:00+00:00",
            detail="ok",
        )

    monkeypatch.setattr("app.api.run_probe", fake_probe)
    client = TestClient(app)
    res = client.post("/jobs/probe")
    assert res.status_code == 200
    assert res.json()["ok"] is True
