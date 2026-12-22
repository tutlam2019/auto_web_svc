from dataclasses import dataclass
import json
from pathlib import Path
import shutil


@dataclass(frozen=True)
class InboxSummary:
    processed: int
    failed: int


def process_inbox(
    incoming_dir: Path,
    processed_dir: Path,
    failed_dir: Path,
) -> InboxSummary:
    processed_dir.mkdir(parents=True, exist_ok=True)
    failed_dir.mkdir(parents=True, exist_ok=True)

    processed = 0
    failed = 0

    for path in sorted(incoming_dir.glob("*.json")):
        if not path.is_file():
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("JSON root must be an object")
            dest = processed_dir / path.name
            shutil.move(str(path), str(dest))
            processed += 1
        except (OSError, json.JSONDecodeError, ValueError):
            dest = failed_dir / path.name
            shutil.move(str(path), str(dest))
            failed += 1

    return InboxSummary(processed=processed, failed=failed)
