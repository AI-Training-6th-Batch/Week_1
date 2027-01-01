"""The three incidents planted in the 3 November logs must be found. 4 November is quiet."""
import datetime as dt

from logtriage.parser import read_records
from logtriage.stats import at_least, bursts


def test_the_three_incidents_are_found(real_logs):
    recs = at_least(read_records(real_logs), "WARN")
    found = {(b["component"], b["start"]) for b in bursts(recs, 5, 20)}
    assert found == {
        ("scanner.DOCK-3", dt.datetime(2026, 11, 3, 9, 30)),
        ("sorter.CV-04", dt.datetime(2026, 11, 3, 14, 0)),
        ("wms-api.http", dt.datetime(2026, 11, 3, 16, 30)),
    }


def test_the_quiet_day_has_no_bursts(real_logs):
    quiet = [p for p in real_logs if "2026-11-04" in p]
    assert bursts(at_least(read_records(quiet), "WARN"), 5, 20) == []
