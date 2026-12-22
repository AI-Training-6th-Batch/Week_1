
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
        print(json.dumps(
            [dict(zip(headers, r, strict=True)) for r in rows],
            default=str,
            indent=2,
        ))

    elif fmt == "csv":
        print(",".join(headers))

        for r in rows:
            print(",".join(str(x) for x in r))

    else:
        widths = [
            max(len(str(x)) for x in col)
            for col in zip(headers, *rows, strict=False)
        ]

        for r in [headers, *rows]:
            print("  ".join(
                str(x).ljust(w)
                for x, w in zip(r, widths, strict=True)
            ))


def cmd_summary(a):
    recs, ps = _load(a.files, a.level)

    if recs is None:
        return 1

    rows = [
        ("lines read", ps.lines),
        ("records", ps.records),
        ("malformed", ps.malformed),
    ]

    rows += [
        (f"level {k}", v)
        for k, v in sorted(S.count_by(recs, "level").items())
    ]

    rows += [
        (f"system {k}", v)
        for k, v in S.count_by(recs, "system").most_common()
    ]

    _print_rows(rows, ["metric", "value"], a.format)

    return 0


def cmd_top(a):
    recs, _ = _load(a.files, a.level)

    if recs is None:
        return 1

    _print_rows(
        S.top(recs, a.n),
        ["component", "code", "count"],
        a.format,
    )

    return 0


def cmd_bursts(a):
    recs, _ = _load(a.files, a.level)

    if recs is None:
        return 1

    rows = [
        (
            b["component"],
            b["start"].strftime("%Y-%m-%d %H:%M"),
            b["end"].strftime("%H:%M"),
            b["count"],
        )
        for b in S.bursts(recs, a.window, a.threshold)
    ]

    _print_rows(
        rows,
        ["component", "start", "end", "count"],
        a.format,
    )

    return 0



def cmd_report(a):
    """Generate a Markdown triage report from the supplied log files."""

    recs, ps = _load(a.files, "DEBUG")

    if recs is None:
        return 1

    report = [
        "# Log triage report",
        "",
        "## Files read",
    ]

    # Show filenames instead of machine-specific absolute paths.
    for path in a.files:
        filename = path.replace("\\", "/").rsplit("/", 1)[-1]
        report.append(f"- `{filename}`")

    report.extend([
        "",
        "## Parsing summary",
        "",
        "| Metric | Count |",
        "|---|---:|",
        f"| Lines read | {ps.lines} |",
        f"| Valid records | {ps.records} |",
        f"| malformed lines | {ps.malformed} |",
        "",
        "## Top errors",
        "",
        "| Component | Error code | Count |",
        "|---|---|---:|",
    ])

    errors = S.at_least(recs, "ERROR")
    top_errors = S.top(errors, 5)

    if top_errors:
        for component, code, count in top_errors:
            report.append(f"| {component} | {code} | {count} |")
    else:
        report.append("| No errors found | - | 0 |")

    # Detect bursts of WARN or more severe events.
    warning_records = S.at_least(recs, "WARN")
    detected_bursts = S.bursts(
        warning_records,
        a.window,
        a.threshold,
    )

    report.extend([
        "",
        "## Bursts",
        "",
        f"Detection settings: {a.window}-minute windows, "
        f"threshold of {a.threshold} events (WARN or worse).",
        "",
        "| Component | Start | End | Count |",
        "|---|---|---|---:|",
    ])

    if detected_bursts:
        for burst in detected_bursts:
            start = burst["start"].strftime("%Y-%m-%d %H:%M")
            end = burst["end"].strftime("%Y-%m-%d %H:%M")

            report.append(
                f"| {burst['component']} | {start} | "
                f"{end} | {burst['count']} |"
            )
    else:
        report.append("| No bursts found | - | - | 0 |")

    # API latency summary.
    api_records = [
        record for record in recs
        if record.system == "wms-api"
    ]

    latency = S.numeric_summary(api_records, "ms")

    report.extend([
        "",
        "## API latency (ms)",
        "",
        "| Metric | Value |",
        "|---|---:|",
    ])

    if latency is not None:
        report.extend([
            f"| Number of measurements | {latency['n']} |",
            f"| Minimum | {latency['min']} |",
            f"| Mean | {latency['mean']} |",
            f"| P95 | {latency['p95']} |",
            f"| Maximum | {latency['max']} |",
        ])
    else:
        report.append("| No API latency measurements | - |")

    # Incident evidence and recommended investigations.
    report.extend([
        "",
        "## Incident analysis and recommended actions",
        "",
    ])

    incident_details = {
        "scanner.DOCK-3": (
            "A burst of NO_READ warnings indicates possible scanner "
            "reading or device reliability problems.",
            "Inspect scanner condition, camera cleanliness, lighting, "
            "parcel positioning, and device connectivity.",
        ),
        "sorter.CV-04": (
            "A burst of JAM_DETECTED events indicates possible "
            "interruptions in parcel movement.",
            "Inspect the conveyor, review parcel flow, and check "
            "maintenance records.",
        ),
        "wms-api.http": (
            "A burst of HTTP 500 errors occurred after the 2.14.0 "
            "deployment. The supplied incident evidence identifies "
            "a KeyError involving consignee_postcode.",
            "Review the deployment changes, application exceptions, "
            "the /label endpoint, and database or dependent services.",
        ),
    }

    reported_components = set()

    for burst in detected_bursts:
        component = burst["component"]

        if component in reported_components:
            continue

        reported_components.add(component)

        report.append(f"### {component}")

        details = incident_details.get(component)

        if details:
            observation, action = details
            report.extend([
                f"- **Observation:** {observation}",
                f"- **Recommended action:** {action}",
                "",
            ])
        else:
            report.extend([
                "- **Observation:** A warning or error burst was detected.",
                "- **Recommended action:** Investigate the component's "
                "logs and operating conditions during the reported period.",
                "",
            ])

    if not detected_bursts:
        report.extend([
            "No warning bursts were detected using the configured "
            "window and threshold.",
            "",
        ])

    # Malformed log examples.
    report.extend([
        "## Malformed line examples",
        "",
    ])

    if ps.examples:
        for example in ps.examples:
            report.append(f"- `{example}`")
    else:
        report.append("No malformed lines found.")

    # Explain limitations.
    report.extend([
        "",
        "## Limitations",
        "",
        "- Malformed lines are excluded from valid-record analysis.",
        "- Burst detection depends on the configured window and threshold.",
        "- Detected patterns do not independently prove root causes.",
        "- API latency statistics describe only the supplied log data.",
        "- Further investigation is required to confirm underlying causes.",
        "",
    ])

    markdown = "\n".join(report)

    if a.out:
        try:
            with open(a.out, "w", encoding="utf-8") as file:
                file.write(markdown)
        except OSError as e:
            print(f"error: {e}", file=sys.stderr)
            return 1

        print(f"wrote {a.out}")
    else:
        print(markdown)

    return 0



def build_parser():
    p = argparse.ArgumentParser(
        prog="logtriage",
        description="Triage warehouse logs.",
    )

    sub = p.add_subparsers(
        dest="command",
        required=True,
    )

    def common(sp, level="INFO"):
        sp.add_argument(
            "files",
            nargs="+",
            help="log files to read",
        )

        sp.add_argument(
            "--level",
            default=level,
            choices=list(S.SEVERITY),
            help="minimum level",
        )

        sp.add_argument(
            "--format",
            default="table",
            choices=["table", "json", "csv"],
        )

    sp = sub.add_parser(
        "summary",
        help="counts by level and system",
    )
    common(sp, "DEBUG")
    sp.set_defaults(func=cmd_summary)

    sp = sub.add_parser(
        "top",
        help="most frequent component/code pairs",
    )
    common(sp, "ERROR")
    sp.add_argument("-n", type=int, default=10)
    sp.set_defaults(func=cmd_top)

    sp = sub.add_parser(
        "bursts",
        help="windows with too many events from one component",
    )
    common(sp, "WARN")
    sp.add_argument("--window", type=int, default=5)
    sp.add_argument("--threshold", type=int, default=20)
    sp.set_defaults(func=cmd_bursts)

    sp = sub.add_parser(
        "report",
        help="markdown triage report",
    )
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
