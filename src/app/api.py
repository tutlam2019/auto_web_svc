from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel

from app.runner import run_batch

app = FastAPI(title="auto_web_svc", version="0.1.0")
DEFAULT_REPORT_PATH = Path("data/reports/last_run.json")


class BatchRequest(BaseModel):
    incoming_dir: str = "data/incoming"
    processed_dir: str = "data/processed"
    failed_dir: str = "data/failed"
    log_file: str = "data/logs/sample.log"
    report_path: str = str(DEFAULT_REPORT_PATH)


def require_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> None:
    expected_key = os.getenv("AUTO_WEB_SVC_API_KEY")
    if not expected_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API key is not configured",
        )
    if x_api_key != expected_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )


def read_report(report_path: Path) -> dict[str, Any]:
    if not report_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No batch report found",
        )
    try:
        data = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Stored batch report is unreadable",
        ) from exc
    if not isinstance(data, dict):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Stored batch report is malformed",
        )
    return data


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/reports/latest", dependencies=[Depends(require_api_key)])
def latest_report() -> dict[str, Any]:
    return read_report(DEFAULT_REPORT_PATH)


@app.post("/batch/run", dependencies=[Depends(require_api_key)])
def batch_run(payload: BatchRequest) -> dict[str, Any]:
    report = run_batch(
        incoming_dir=Path(payload.incoming_dir),
        processed_dir=Path(payload.processed_dir),
        failed_dir=Path(payload.failed_dir),
        log_file=Path(payload.log_file),
        report_path=Path(payload.report_path),
    )
    return {
        "ran_at": report.ran_at,
        "inbox": report.inbox,
        "log_summary": report.log_summary,
    }