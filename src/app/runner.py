from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path

from app.inbox import InboxSummary, process_inbox
from app.log_summary import LogSummary, summarize_log


@dataclass(frozen=True)
class RunReport:
    ran_at: str
    inbox: InboxSummary
    log_summary: LogSummary | None


def run_batch(
    incoming_dir: Path,
    processed_dir: Path,
    failed_dir: Path,
    log_file: Path | None,
    report_path: Path,
) -> RunReport:
    inbox_summary = process_inbox(incoming_dir, processed_dir, failed_dir)
    log_summary = summarize_log(log_file) if (log_file and log_file.is_file()) else None

    report = RunReport(
        ran_at=datetime.now(timezone.utc).isoformat(),
        inbox=inbox_summary,
        log_summary=log_summary,
    )

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return report