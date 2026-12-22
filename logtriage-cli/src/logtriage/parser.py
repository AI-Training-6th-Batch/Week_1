
"""Parse one log line into a Record. Never crash on a bad line: count it and move on.

A good line looks like this (five fields separated by " | "):
2026-11-03 14:02:11,410 | ERROR | sorter.CV-04 | JAM_DETECTED | lane=12 parcel=HL12345678 dwell_ms=5400
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from typing import Iterable, Iterator

LEVELS = ("DEBUG", "INFO", "WARN", "ERROR", "CRITICAL")
TIME_FORMAT = "%Y-%m-%d %H:%M:%S,%f"


@dataclass(frozen=True)
class Record:
    time: dt.datetime
    level: str
    component: str
    code: str
    fields: dict = field(default_factory=dict, hash=False, compare=False)

    @property
    def system(self) -> str:
        """The part before the dot: sorter, scanner, wms-api."""
        return self.component.split(".", 1)[0]


def parse_fields(text: str) -> dict:
    """Convert key=value tokens into a dictionary."""
    result = {}

    for token in text.split():
        if "=" in token:
            key, value = token.split("=", 1)

            if key:
                result[key] = value

    return result


def parse_line(line: str) -> Record | None:
    """Return a Record, or None if the line is not a valid log record."""
    parts = line.split(" | ")

    if len(parts) != 5:
        return None

    time_text, level, component, code, rest = (
        part.strip() for part in parts
    )

    if level not in LEVELS:
        return None

    if not component or not code:
        return None

    try:
        timestamp = dt.datetime.strptime(time_text, TIME_FORMAT)
    except ValueError:
        return None

    return Record(
        time=timestamp,
        level=level,
        component=component,
        code=code,
        fields=parse_fields(rest),
    )


@dataclass
class ParseStats:
    lines: int = 0
    records: int = 0
    malformed: int = 0
    examples: list = field(default_factory=list)


def read_records(
    paths: Iterable[str],
    stats: ParseStats | None = None,
) -> Iterator[Record]:
    """Stream records from many files without loading them into memory."""
    if stats is None:
        stats = ParseStats()

    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as file:
            for raw_line in file:
                line = raw_line.rstrip("\r\n")

                # Ignore blank lines.
                if not line.strip():
                    continue

                stats.lines += 1

                record = parse_line(line)

                if record is None:
                    stats.malformed += 1

                    # Keep only the first five malformed examples.
                    if len(stats.examples) < 5:
                        stats.examples.append(line.strip()[:80])

                    continue

                stats.records += 1
                yield record
