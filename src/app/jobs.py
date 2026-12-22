from dataclasses import dataclass
from datetime import datetime, timezone
import json
import logging
import time
import httpx

logger = logging.getLogger("app.jobs")


@dataclass(frozen=True)
class ProbeResult:
    ok: bool
    attempts: int
    status_code: int | None
    latency_ms: float
    checked_at: str
    detail: str


def run_probe(url: str, timeout_s: float = 5.0, retries: int = 2) -> ProbeResult:
    start = time.perf_counter()
    timestamp = datetime.now(timezone.utc).isoformat()
    last_status: int | None = None
    last_detail = "no response"

    for attempt in range(1, retries + 2):
        try:
            with httpx.Client(timeout=timeout_s) as client:
                resp = client.get(url)
            last_status = resp.status_code
            if resp.is_success:
                result = ProbeResult(
                    ok=True,
                    attempts=attempt,
                    status_code=resp.status_code,
                    latency_ms=round((time.perf_counter() - start) * 1000, 2),
                    checked_at=timestamp,
                    detail="ok",
                )
                break
            last_detail = resp.reason_phrase or f"HTTP {resp.status_code}"
        except httpx.HTTPError as exc:
            last_detail = str(exc) or exc.__class__.__name__
    else:
        result = ProbeResult(
            ok=False,
            attempts=retries + 1,
            status_code=last_status,
            latency_ms=round((time.perf_counter() - start) * 1000, 2),
            checked_at=timestamp,
            detail=last_detail,
        )

    logger.info(
        json.dumps(
            {
                "event": "http_probe",
                "url": url,
                "ok": result.ok,
                "attempts": result.attempts,
                "status_code": result.status_code,
                "latency_ms": result.latency_ms,
                "detail": result.detail,
            }
        )
    )
    return result
