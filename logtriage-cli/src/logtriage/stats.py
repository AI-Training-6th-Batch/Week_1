"""Counting, ranking, and finding bursts. Pure functions: easy to test."""
from __future__ import annotations

import datetime as dt  # noqa: F401  (you will need it for TODO 3)
from collections import Counter, defaultdict  # noqa: F401  (you will need it for TODO 3)
from typing import Iterable

from logtriage.parser import Record

SEVERITY = {"DEBUG": 0, "INFO": 1, "WARN": 2, "ERROR": 3, "CRITICAL": 4}


def at_least(records: Iterable[Record], level: str) -> list[Record]:
    """Records at `level` or more severe."""
    result = []
    for record in records:
        if SEVERITY[record.level] >= SEVERITY[level]:
            result.append(record)
    return result
    


def count_by(records: Iterable[Record], key: str) -> Counter:
    """Count records by an attribute: 'level', 'system', 'component' or 'code'."""
    counts = Counter()
    for record in records:
        value = getattr(record,key)
        counts[value] += 1
    return counts


def top(records: Iterable[Record], n: int = 10) -> list[tuple[str, str, int]]:
    """Most frequent (component, code) pairs: the first thing on-call should read."""
    counts = Counter()
    for record in records:
        pair = (record.component,record.code)
        counts[pair] += 1
        
    result =[]
    for (component,code), count in counts.most_common (n):
        result.append((component,code,count))
    return result

def bursts(records: Iterable[Record], window_min: int = 5, threshold: int = 20) -> list[dict]:
    """Time windows where one component logs at least `threshold` matching records.
    Windows are aligned to the clock (14:00, 14:05, ...). Adjacent hot windows are merged."""
    # TODO 3: 1. put each record in a clock-aligned window per component
    #            (round the time DOWN to a multiple of window_min minutes).
    #         2. keep windows with count >= threshold.
    #         3. merge windows that follow each other (start + window == next start).
    #         4. return dicts {component, start, end, count}, biggest count first.
    #   Spec: tests/test_stats.py and tests/test_real_logs.py
    counts = Counter()
    for record in records:
        minute = record.time.minute - record.time.minute % window_min
        start = record.time.replace(minute=minute, second=0, microsecond=0)
        counts[(record.component, start)] += 1
        
    hot = []
    for (component, start), count in counts.items():
        if count >= threshold:
            hot.append((component, start, count))
    hot.sort()
    
    result = []
    for component, start, count in hot:
        end = start + dt.timedelta(minutes=window_min)
        if result and result[-1]["component"] == component and result[-1]["end"] == start:
            result[-1]["end"] = end
            result[-1]["count"] += count
        else:
            result.append({"component": component, "start": start, "end": end, "count": count})
    result.sort(key=lambda burst: burst["count"], reverse=True)
    return result
    


def numeric_summary(records: Iterable[Record], field: str) -> dict | None:
    """min / mean / p95 / max of a numeric field such as 'ms' or 'dwell_ms'."""
    # TODO 4: collect float(r.fields[field]) where the value is a number; return None if none.
    #   Return {"n", "min", "mean" (1 decimal), "p95", "max"}. p95 = sorted value at index
    #   int(round(0.95 * (n - 1))).
    raise NotImplementedError("TODO 4: numeric_summary")
