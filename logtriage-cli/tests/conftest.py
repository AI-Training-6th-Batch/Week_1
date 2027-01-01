import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOOD = "2026-11-03 14:02:11,410 | ERROR | sorter.CV-04 | JAM_DETECTED | lane=12 parcel=HL12345678 dwell_ms=5400"


@pytest.fixture
def log_file(tmp_path):
    lines = [
        GOOD,
        "2026-11-03 14:03:00,000 | INFO | sorter.CV-01 | SORTED | lane=3 parcel=HL11111111 ms=250",
        "",                                                   # blank: skipped, not malformed
        "2026-11-03 14:0",                                    # truncated
        "\x00\x00##@@ garbled frame ##",                      # junk
        "Traceback (most recent call last):",                 # continuation line, not a record
        "2026-11-03 14:04:00,000 | LOUD | sorter.CV-01 | SORTED | lane=3",   # unknown level
        "2026-11-03 14:05:00,000 | WARN | scanner.DOCK-3 | NO_READ | attempt=2 conveyor=CV-01",
    ]
    p = tmp_path / "sample.log"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(p)


@pytest.fixture
def real_logs():
    d = os.path.join(ROOT, "logs")
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".log"))
