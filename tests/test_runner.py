from pathlib import Path
from app.runner import run_batch


def test_run_batch_writes_report(tmp_path: Path) -> None:
    incoming = tmp_path / "incoming"
    processed = tmp_path / "processed"
    failed = tmp_path / "failed"
    log_file = tmp_path / "app.log"
    report_path = tmp_path / "reports" / "last_run.json"

    incoming.mkdir()
    (incoming / "ok.json").write_text('{"task": "ping"}', encoding="utf-8")
    log_file.write_text("INFO started\nERROR failed once\n", encoding="utf-8")

    report = run_batch(incoming, processed, failed, log_file, report_path)

    assert report.inbox.processed == 1
    assert report.inbox.failed == 0
    assert report.log_summary is not None
    assert report.log_summary.levels == {"ERROR": 1, "INFO": 1}
    assert report_path.exists()