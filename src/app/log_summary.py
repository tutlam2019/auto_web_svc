from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import argparse


@dataclass(frozen=True)
class LogSummary:
    lines: int
    words: int
    levels: dict[str, int]


def summarize_log(path: Path) -> LogSummary:
    levels: Counter[str] = Counter()
    line_count = 0
    word_count = 0

    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line_count += 1
            stripped = line.strip()
            if not stripped:
                continue
            word_count += len(stripped.split())
            upper = stripped.upper()
            for tag in ("ERROR", "WARN", "WARNING", "INFO"):
                if tag in upper:
                    normalized = "WARNING" if tag == "WARN" else tag
                    levels[normalized] += 1
                    break

    return LogSummary(
        lines=line_count,
        words=word_count,
        levels=dict(sorted(levels.items())),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize a log or text file.")
    parser.add_argument("file", type=Path, help="Path to the log file")
    args = parser.parse_args(argv)

    if not args.file.is_file():
        raise SystemExit(f"File not found: {args.file}")

    summary = summarize_log(args.file)
    print(f"lines={summary.lines} words={summary.words} levels={summary.levels}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
