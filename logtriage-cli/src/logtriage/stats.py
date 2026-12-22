"""Counting, ranking, and finding bursts. Pure functions: easy to test."""
from __future__ import annotations

import datetime as dt  # noqa: F401  (you will need it for TODO 3)
from collections import Counter, defaultdict  # noqa: F401  (you will need it for TODO 3)
from typing import Iterable

from logtriage.parser import Record

SEVERITY = {"DEBUG": 0, "INFO": 1, "WARN": 2, "ERROR": 3, "CRITICAL": 4}


def at_least(records: Iterable[Record], level: str) -> list[Record]:
    """Records at `level` or more severe."""
    min_rank = SEVERITY[level]
    return [r for r in records if SEVERITY[r.level] >= min_rank]


def count_by(records: Iterable[Record], key: str) -> Counter:
    """Count records by an attribute: 'level', 'system', 'component' or 'code'."""
    # TODO 2b: a Counter of getattr(record, key).
    counts: Counter = Counter()
    for r in records:
        counts[getattr(r, key)] += 1
    return counts


def top(records: Iterable[Record], n: int = 10) -> list[tuple[str, str, int]]:
    """Most frequent (component, code) pairs: the first thing on-call should read."""
    # TODO 2c: count (component, code) pairs; return [(component, code, count), ...] most common first.
    counts: Counter[tuple[str, str]] = Counter()
    for r in records:
        counts[(r.component, r.code)] +=1
    return [(comp, code, cnt) for (comp, code), cnt in counts.most_common(n)]


def bursts(records: Iterable[Record], window_min: int = 5, threshold: int = 20) -> list[dict]:
    """Time windows where one component logs at least `threshold` matching records.
    Windows are aligned to the clock (14:00, 14:05, ...). Adjacent hot windows are merged."""
    # TODO 3: 1. put each record in a clock-aligned window per component
    #            (round the time DOWN to a multiple of window_min minutes).
    #         2. keep windows with count >= threshold.
    #         3. merge windows that follow each other (start + window == next start).
    #         4. return dicts {component, start, end, count}, biggest count first.
    #   Spec: tests/test_stats.py and tests/test_real_logs.py
    raise NotImplementedError("TODO 3: bursts")


def numeric_summary(records: Iterable[Record], field: str) -> dict | None:
    """min / mean / p95 / max of a numeric field such as 'ms' or 'dwell_ms'."""
    # TODO 4: collect float(r.fields[field]) where the value is a number; return None if none.
    #   Return {"n", "min", "mean" (1 decimal), "p95", "max"}. p95 = sorted value at index
    #   int(round(0.95 * (n - 1))).
    raise NotImplementedError("TODO 4: numeric_summary")
