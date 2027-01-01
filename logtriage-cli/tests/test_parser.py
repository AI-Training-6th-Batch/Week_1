import datetime as dt
import types

from conftest import GOOD

from logtriage.parser import ParseStats, parse_fields, parse_line, read_records


def test_a_good_line_becomes_a_record():
    r = parse_line(GOOD)
    assert r.time == dt.datetime(2026, 11, 3, 14, 2, 11, 410000)
    assert (r.level, r.component, r.code, r.system) == ("ERROR", "sorter.CV-04", "JAM_DETECTED", "sorter")
    assert r.fields == {"lane": "12", "parcel": "HL12345678", "dwell_ms": "5400"}


def test_fields_without_equals_are_ignored():
    assert parse_fields("a=1 junk b=two =x") == {"a": "1", "b": "two"}


def test_bad_lines_return_none_instead_of_crashing():
    for bad in ["", "2026-11-03 14:0", "\x00\x00## junk", "Traceback (most recent call last):",
                "2026-11-03 14:04:00,000 | LOUD | sorter.CV-01 | SORTED | lane=3",
                "2026-13-45 99:99:99,000 | INFO | sorter.CV-01 | SORTED | lane=3",
                "2026-11-03 14:04:00,000 | INFO |  | SORTED | lane=3"]:
        assert parse_line(bad) is None, bad


def test_read_records_counts_malformed_and_skips_blank_lines(log_file):
    ps = ParseStats()
    recs = list(read_records([log_file], ps))
    assert len(recs) == 3
    assert (ps.lines, ps.records, ps.malformed) == (7, 3, 4)
    assert len(ps.examples) == 4


def test_read_records_streams(log_file):
    assert isinstance(read_records([log_file]), types.GeneratorType)
