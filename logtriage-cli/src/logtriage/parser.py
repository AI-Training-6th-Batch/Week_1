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
    component: str          # e.g. "sorter.CV-04"
    code: str               # e.g. "JAM_DETECTED"
    fields: dict = field(default_factory=dict, hash=False, compare=False)

    @property
    def system(self) -> str:
        """The part before the dot: sorter, scanner, wms-api."""
        return self.component.split(".", 1)[0]


def parse_fields(text: str) -> dict:
    """'lane=12 parcel=HL1 ms=300' -> {'lane': '12', 'parcel': 'HL1', 'ms': '300'}. Ignores tokens without '='."""
    # TODO 1a: split on whitespace; keep tokens shaped key=value (key not empty).
    result = {}
    for item in text.split():
        key,sign,value=item.partition ("=")
        if key and sign:
            result[key] = value
    return result


def parse_line(line: str) -> Record | None:
    """Return a Record, or None if the line is not a valid log record."""
    # TODO 1b: split on " | " into exactly 5 parts; strip each part.
    #   Return None if: not 5 parts, level not in LEVELS, empty component or code,
    #   or the timestamp does not parse with TIME_FORMAT (catch ValueError).
    #   Otherwise return Record(time, level, component, code, parse_fields(rest)).
    
    parts = line.rstrip("\n").split("|")
    if len(parts) != 5:
        return None
    time, level, componenet, code, rest = (p.strip() for p in parts)
    
    if level not in LEVELS or not componenet or not code:
        return None
    try:
        when = dt.datetime.strptime(time, TIME_FORMAT)
    except ValueError:
        return None
    return Record(when,level,componenet, code, parse_fields(rest))


@dataclass
class ParseStats:
    lines: int = 0
    records: int = 0
    malformed: int = 0
    examples: list = field(default_factory=list)     # first few bad lines, for the report


def read_records(paths: Iterable[str], stats: ParseStats | None = None) -> Iterator[Record]:
    """Stream records from many files without loading them into memory.
    Bad bytes are replaced, not fatal; blank lines are skipped and not counted as malformed."""
    # TODO 1c: for each path, open with encoding="utf-8", errors="replace" and loop over lines.
    #   Skip blank lines (do not count them). Count every other line in stats.lines.
    #   parse_line -> None: stats.malformed += 1 and keep the first 5 examples (80 chars).
    #   Otherwise stats.records += 1 and `yield` the record (a generator: never load whole files).
    
    stats = stats if stats is not None else ParseStats()
    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as file:
            for line in file:
                if not line.strip():
                    continue
                stats.lines +=1
                record= parse_line(line)
                if record is None:
                    stats.malformed +=1
                    
                    if len(stats.examples) <5:
                        stats.examples.append (line.strip()[:80])
                        continue
                    
                stats.records +=1
                yield record
