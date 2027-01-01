import datetime as dt

from logtriage.parser import Record
from logtriage.stats import at_least, bursts, count_by, numeric_summary, top

T0 = dt.datetime(2026, 11, 3, 14, 0)


def rec(minute, level="ERROR", comp="sorter.CV-04", code="JAM_DETECTED", **fields):
    return Record(T0 + dt.timedelta(minutes=minute), level, comp, code, {k: str(v) for k, v in fields.items()})


def test_at_least_keeps_the_level_and_worse():
    rs = [rec(0, "INFO"), rec(0, "WARN"), rec(0, "ERROR")]
    assert [r.level for r in at_least(rs, "WARN")] == ["WARN", "ERROR"]


def test_count_by_system_and_level():
    rs = [rec(0), rec(0, comp="scanner.DOCK-1"), rec(0, "INFO")]
    assert count_by(rs, "system") == {"sorter": 2, "scanner": 1}
    assert count_by(rs, "level") == {"ERROR": 2, "INFO": 1}


def test_top_ranks_component_code_pairs():
    rs = [rec(0)] * 3 + [rec(0, comp="wms-api.http", code="HTTP_500")] * 5
    assert top(rs, 2) == [("wms-api.http", "HTTP_500", 5), ("sorter.CV-04", "JAM_DETECTED", 3)]


def test_bursts_merges_adjacent_windows_and_respects_the_threshold():
    rs = [rec(m) for m in [0, 1, 2, 5, 6, 7, 30]]                 # 3 in 14:00, 3 in 14:05, 1 in 14:30
    found = bursts(rs, window_min=5, threshold=3)
    assert len(found) == 1
    b = found[0]
    assert (b["start"], b["end"], b["count"]) == (T0, T0 + dt.timedelta(minutes=10), 6)
    assert bursts(rs, window_min=5, threshold=4) == []


def test_bursts_are_per_component():
    rs = [rec(0), rec(1), rec(2, comp="sorter.CV-01")]
    assert bursts(rs, 5, 3) == []


def test_numeric_summary():
    rs = [rec(0, ms=v) for v in [10, 20, 30, 40, 1000]] + [rec(0, ms="n/a"), rec(0)]
    s = numeric_summary(rs, "ms")
    assert s["n"] == 5 and s["min"] == 10 and s["max"] == 1000 and s["mean"] == 220.0
    assert numeric_summary(rs, "missing_field") is None
