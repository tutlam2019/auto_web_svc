import logging
from fastapi import FastAPI
from app.config import Settings
from app.jobs import ProbeResult, run_probe

logging.basicConfig(level=logging.INFO, format="%(message)s")
settings = Settings.from_env()
app = FastAPI(title="Auto Web Service", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/jobs/probe", response_model=ProbeResult)
def trigger_probe() -> ProbeResult:
    return run_probe(
        url=settings.target_url,
        timeout_s=settings.timeout_s,
        retries=settings.retries,
    )
