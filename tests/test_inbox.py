from pathlib import Path
from app.inbox import process_inbox


def test_process_inbox_routes_valid_and_invalid_files(tmp_path: Path) -> None:
    incoming = tmp_path / "incoming"
    processed = tmp_path / "processed"
    failed = tmp_path / "failed"
    incoming.mkdir()

    (incoming / "ok.json").write_text('{"job": "sync"}', encoding="utf-8")
    (incoming / "bad.json").write_text("{broken", encoding="utf-8")

    summary = process_inbox(incoming, processed, failed)

    assert summary.processed == 1
    assert summary.failed == 1
    assert (processed / "ok.json").exists()
    assert (failed / "bad.json").exists()
