# logtriage

A small command line tool that turns thousands of Harbourline DC-1 warehouse log lines
into a short list of what needs attention. Standard library only.

## Set up

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest -q                     # 17 tests: all fail now, all pass when you are done
```

## Use

```bash
logtriage summary logs/*.log                      # counts by level and system
logtriage top logs/*.log --level ERROR -n 5       # most frequent errors
logtriage bursts logs/*.log --window 5 --threshold 20
logtriage report logs/*.log --out triage_report.md
```

Every command takes `--format table|json|csv` (except `report`, which writes markdown).

## Log format

```
2026-11-03 14:02:11,410 | ERROR | sorter.CV-04 | JAM_DETECTED | lane=12 parcel=HL12345678 dwell_ms=5400
time                      level   component      code           fields (key=value)
```

## Layout

| Path | What it does | Your TODO |
|---|---|---|
| `src/logtriage/parser.py` | One line to one `Record`; never crash on a bad line | 1a, 1b, 1c |
| `src/logtriage/stats.py` | Filter, count, rank, find bursts, numeric summary | 2a-2c, 3, 4 |
| `src/logtriage/cli.py` | Commands and output formats | 5 (`report`) |
| `tests/` | The spec: parser, stats, CLI, and the real incidents | Given |
| `logs/` | Two days of sorter, scanner, and API logs | Given |
