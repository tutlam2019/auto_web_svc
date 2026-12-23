from pathlib import Path
from app.log_summary import summarize_log


def test_summarize_log_counts_lines_words_and_levels(tmp_path: Path) -> None:
    log_file = tmp_path / "sample.log"
    log_file.write_text(
        "INFO startup complete\nWARN slow disk\nerror timeout\n\n",
        encoding="utf-8",
    )

    summary = summarize_log(log_file)

    assert summary.lines == 4
    assert summary.words == 8
    assert summary.levels == {"ERROR": 1, "INFO": 1, "WARNING": 1}
