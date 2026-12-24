"""Command line interface.

    logtriage summary logs/*.log
    logtriage top logs/*.log --level ERROR -n 5
    logtriage bursts logs/*.log --level WARN --window 5 --threshold 20
    logtriage report logs/*.log --out triage_report.md

Exit codes: 0 ok, 1 nothing to read, 2 bad arguments (argparse).
"""
from __future__ import annotations

import argparse
import json
import sys

from logtriage import parser as P
from logtriage import stats as S


def _load(paths, level):
    ps = P.ParseStats()
    try:
        recs = list(P.read_records(paths, ps))
    except FileNotFoundError as e:
        print(f"error: {e.filename}: no such file", file=sys.stderr)
        return None, ps
    return S.at_least(recs, level), ps


def _print_rows(rows, headers, fmt):
    if fmt == "json":
        print(json.dumps([dict(zip(headers, r, strict=True)) for r in rows], default=str, indent=2))
    elif fmt == "csv":
        print(",".join(headers))
        for r in rows:
            print(",".join(str(x) for x in r))
    else:
        widths = [max(len(str(x)) for x in col) for col in zip(headers, *rows, strict=False)]
        for r in [headers, *rows]:
            print("  ".join(str(x).ljust(w) for x, w in zip(r, widths, strict=True)))


def cmd_summary(a):
    recs, ps = _load(a.files, a.level)
    if recs is None:
        return 1
    rows = [("lines read", ps.lines), ("records", ps.records), ("malformed", ps.malformed)]
    rows += [(f"level {k}", v) for k, v in sorted(S.count_by(recs, "level").items())]
    rows += [(f"system {k}", v) for k, v in S.count_by(recs, "system").most_common()]
    _print_rows(rows, ["metric", "value"], a.format)
    return 0


def cmd_top(a):
    recs, _ = _load(a.files, a.level)
    if recs is None:
        return 1
    _print_rows(S.top(recs, a.n), ["component", "code", "count"], a.format)
    return 0


def cmd_bursts(a):
    recs, _ = _load(a.files, a.level)
    if recs is None:
        return 1
    rows = [(b["component"], b["start"].strftime("%Y-%m-%d %H:%M"), b["end"].strftime("%H:%M"), b["count"])
            for b in S.bursts(recs, a.window, a.threshold)]
    _print_rows(rows, ["component", "start", "end", "count"], a.format)
    return 0

def _md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |",
             "|" + " --- |" * len(headers)]
    lines += ["| " + " | ".join(str(x) for x in row) + " |" for row in rows]
    return "\n".join(lines)

def cmd_report(a):
    recs, ps = _load(a.files, "DEBUG")  # load everything, filter per section
    if recs is None:
        return 1

    errors = S.top(S.at_least(recs, "ERROR"), 5)
    found = S.bursts(S.at_least(recs, "WARN"), a.window, a.threshold)
    burst_rows = [(b["component"], b["start"].strftime("%Y-%m-%d %H:%M"),
                   b["end"].strftime("%H:%M"), b["count"]) for b in found]
    latency = S.numeric_summary([r for r in recs if r.system == "wms-api"], "ms")

    parts = [
        "# Log triage report",
        "Files read:\n" + "\n".join(f"- {path}" for path in a.files),
        f"Lines: {ps.lines}, records: {ps.records}, malformed: {ps.malformed}",
        "## Top errors",
        _md_table(["component", "code", "count"], errors),
        "## Bursts",
        f"Window: {a.window} minutes, threshold: {a.threshold}, level: WARN or worse.",
        _md_table(["component", "start", "end", "count"], burst_rows)
        if burst_rows else "No bursts found.",
        "## API latency (ms)",
        _md_table(list(latency), [latency.values()])
        if latency else "No latency data.",
    ]
    text = "\n\n".join(parts) + "\n"

    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {a.out}")
    else:
        print(text)
    return 0

def build_parser():
    p = argparse.ArgumentParser(prog="logtriage", description="Triage warehouse logs.")
    sub = p.add_subparsers(dest="command", required=True)

    def common(sp, level="INFO"):
        sp.add_argument("files", nargs="+", help="log files to read")
        sp.add_argument("--level", default=level, choices=list(S.SEVERITY), help="minimum level")
        sp.add_argument("--format", default="table", choices=["table", "json", "csv"])

    sp = sub.add_parser("summary", help="counts by level and system")
    common(sp, "DEBUG")
    sp.set_defaults(func=cmd_summary)
    sp = sub.add_parser("top", help="most frequent component/code pairs")
    common(sp, "ERROR")
    sp.add_argument("-n", type=int, default=10)
    sp.set_defaults(func=cmd_top)
    sp = sub.add_parser("bursts", help="windows with too many events from one component")
    common(sp, "WARN")
    sp.add_argument("--window", type=int, default=5, help="minutes")
    sp.add_argument("--threshold", type=int, default=20)
    sp.set_defaults(func=cmd_bursts)
    sp = sub.add_parser("report", help="markdown triage report")
    sp.add_argument("files", nargs="+")
    sp.add_argument("--window", type=int, default=5)
    sp.add_argument("--threshold", type=int, default=20)
    sp.add_argument("--out")
    sp.set_defaults(func=cmd_report)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
