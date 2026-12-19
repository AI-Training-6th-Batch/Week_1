cat <<'EOF' > README.md
# Week 1 — Python for AI/ML: `logtriage` CLI

Trainee Engineering Programme · Engineering Batch 6

## Overview

`logtriage` is a fault-tolerant Python command-line utility built for Harbourline Logistics (DC-1) to ingest, parse, aggregate, and triage warehouse operational logs without crashing on malformed input. It streams approximately 77,000 log lines across six files (sorter, scanner, and WMS API logs from 3 and 4 November 2026), ranks failure modes, detects clock-aligned incident bursts, exports machine-readable outputs, and produces a one-page triage report.

## Design Rules

- **Never crash on bad input:** Handle truncated lines, blank lines, null bytes, stack traces, and garbage bytes using `utf-8` with `errors="replace"`; record malformed counts and sample errors without aborting processing.
- **Stream, do not load:** Yield records one line at a time via generators so memory usage stays bounded regardless of file size.
- **Tests as specification:** Satisfy all 17 pre-defined tests and maintain clean linting without modifying the test suite.

## Setup

Requires Python 3.10 or newer. Runtime dependencies are limited to the Python standard library; `pytest` and `ruff` are used for development.

```bash
cd logtriage-cli
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
