
"""Counting, ranking, and finding bursts. Pure functions: easy to test."""
from __future__ import annotations

import datetime as dt
from collections import Counter, defaultdict
from typing import Iterable

from logtriage.parser import Record

SEVERITY = {
    "DEBUG": 0,
    "INFO": 1,
    "WARN": 2,
    "ERROR": 3,
    "CRITICAL": 4,
}


def at_least(records: Iterable[Record], level: str) -> list[Record]:
    """Records at `level` or more severe."""
    minimum_severity = SEVERITY[level]

    return [
        record
        for record in records
        if SEVERITY[record.level] >= minimum_severity
    ]


def count_by(records: Iterable[Record], key: str) -> Counter:
    """Count records by an attribute: 'level', 'system', 'component' or 'code'."""
    return Counter(getattr(record, key) for record in records)


def top(records: Iterable[Record], n: int = 10) -> list[tuple[str, str, int]]:
    """Most frequent (component, code) pairs."""
    counts = Counter(
        (record.component, record.code)
        for record in records
    )

    return [
        (component, code, count)
        for (component, code), count in counts.most_common(n)
    ]


def bursts(
    records: Iterable[Record],
    window_min: int = 5,
    threshold: int = 20,
) -> list[dict]:
    """Find busy time windows for each component and merge adjacent windows."""

    if window_min <= 0:
        raise ValueError("window_min must be greater than zero")

    windows = defaultdict(Counter)

    # Step 1: Count records in clock-aligned windows per component.
    for record in records:
        time = record.time

        minute = (time.minute // window_min) * window_min

        window_start = time.replace(
            minute=minute,
            second=0,
            microsecond=0,
        )

        windows[record.component][window_start] += 1

    results = []

    # Step 2: Find windows that meet the threshold.
    for component, component_windows in windows.items():

        hot_windows = sorted(
            (start, count)
            for start, count in component_windows.items()
            if count >= threshold
        )

        if not hot_windows:
            continue

        # Step 3: Merge adjacent hot windows.
        current_start = hot_windows[0][0]
        current_end = current_start + dt.timedelta(minutes=window_min)
        current_count = hot_windows[0][1]

        for start, count in hot_windows[1:]:

            if start == current_end:
                current_end += dt.timedelta(minutes=window_min)
                current_count += count

            else:
                results.append({
                    "component": component,
                    "start": current_start,
                    "end": current_end,
                    "count": current_count,
                })

                current_start = start
                current_end = start + dt.timedelta(minutes=window_min)
                current_count = count

        # Add the final group.
        results.append({
            "component": component,
            "start": current_start,
            "end": current_end,
            "count": current_count,
        })

    # Step 4: Biggest bursts first.
    results.sort(key=lambda burst: burst["count"], reverse=True)

    return results


def numeric_summary(records: Iterable[Record], field: str) -> dict | None:
    """Calculate min, mean, p95 and max of a numeric field."""

    values = []

    for record in records:
        value = record.fields.get(field)

        if value is None:
            continue

        try:
            values.append(float(value))
        except (ValueError, TypeError):
            continue

    if not values:
        return None

    values.sort()

    n = len(values)

    mean = sum(values) / n
    p95_index = int(round(0.95 * (n - 1)))

    return {
        "n": n,
        "min": values[0],
        "mean": round(mean, 1),
        "p95": values[p95_index],
        "max": values[-1],
}
