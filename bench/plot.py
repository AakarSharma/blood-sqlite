"""Render a verified in-memory comparison or disk commit report as a standalone SVG."""

import argparse
from html import escape
from math import ceil, log2
from pathlib import Path

import commits
from run import BenchmarkError
from verify import read_report, verify_report


INK = "#18293D"
MUTED = "#536679"
SQLITE = "#12629B"
BLOOD = "#B33343"


def label(x, y, value, size=18, color=INK, weight=400, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
    )


def commit_chart(report):
    commits.verify_report(report)
    cases = sorted(report["cases"], key=lambda c: -c["summary"]["sqlite_over_blood"])
    start, pitch = 184, 36
    bottom = start + len(cases) * pitch
    height = bottom + 79
    ticks = max(1, ceil(max(
        abs(log2(value))
        for case in cases
        for value in [*case["summary"]["ci95"], case["summary"]["sqlite_over_blood"]]
    )))

    def x(value):
        return 511 + 192 * log2(value) / ticks

    labels = [("Workload", 30), ("SQLite ms", 825), ("Blood ms", 936), ("Ratio", 1051)]
    smoke = " · smoke test" if report["kind"] == "commit-smoke" else ""
    n = report["config"]["measurement_pairs"]
    title = f"Default disk commits{smoke}"
    subtitle = (f"Blood SQLite {report['blood_version']} and SQLite {report['engines'][0]['version']}"
                f"   /   {len(cases)} workloads   /   {n} measured pairs per workload")
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 {height}" '
        'role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title>',
        '<desc id="desc">CLI medians in milliseconds. Dots show SQLite time divided by Blood time. '
        'Horizontal lines are per-workload 95% paired bootstrap intervals. Gray intervals include parity.</desc>',
        '<rect width="100%" height="100%" fill="#FFFFFF"/>',
        '<g font-family="system-ui,sans-serif" style="font-variant-numeric:tabular-nums">',
        label(30, 48, title, 31, INK, 700),
        label(30, 80, subtitle, 18, MUTED),
        label(453, 120, "SQLite faster", 16, SQLITE, 600, "end"),
        label(569, 120, "Blood faster", 16, BLOOD, 600),
        f'<path d="M30 167H1050M30 {bottom}H1050" stroke="#BECAD4"/>',
    ]
    for name, pos in labels:
        out.append(label(pos, 150, name, 16, MUTED, 600, "start" if pos == 30 else "end"))
    for step in range(-ticks, ticks + 1, max(1, ticks // 2)):
        location = x(2 ** step)
        color = "#8495A6" if step == 0 else "#E3EAF0"
        out.append(f'<path d="M{location:g} 167V{bottom}" stroke="{color}"/>')
        out.append(label(location, 150, f"{2 ** step:.3g}×", 15, MUTED, 500, "middle"))
    for i, case in enumerate(cases):
        y = start + i * pitch
        summary = case["summary"]
        low, high = summary["ci95"]
        ratio = summary["sqlite_over_blood"]
        color = BLOOD if low > 1 else SQLITE if high < 1 else MUTED
        out.extend([
            '<g>',
            f'<title>{escape(case["name"])} · 95% interval [{low:.3f}, {high:.3f}]</title>',
            label(30, y + 6, case["name"], 17),
            f'<path d="M{x(low):.2f} {y}H{x(high):.2f}" stroke="{color}" stroke-width="3"/>',
            f'<circle cx="{x(ratio):.2f}" cy="{y}" r="5" fill="{color}"/>',
        ])
        for pos, name in zip((825, 936), commits.LABELS):
            ms = summary["timings"][name]["median_ns"] / 1e6
            out.append(label(pos, y + 6, f"{ms:.3f}", 17, anchor="end"))
        out.append(label(1051, y + 6, f"{ratio:.2f}×", 17, color, 600, "end"))
        out.append("</g>")
    out.extend([
        label(30, bottom + 31, "Dots show SQLite median ÷ Blood median. Lines show 95% paired bootstrap intervals.", 16, MUTED),
        label(30, bottom + 55, "Gray intervals include 1×. Each timing includes startup, SQL and all commits for one script.", 16, MUTED),
        "</g></svg>",
    ])
    return "\n".join(out) + "\n"


def render(report, rows=None):
    if isinstance(report, dict) and report.get("kind") in ("disk-commits", "commit-smoke"):
        if rows is not None:
            raise BenchmarkError("--rows only applies to the in-memory comparison")
        return commit_chart(report)
    verify_report(report)
    if report["kind"] != "blood-sqlite-vs-sqlite":
        raise BenchmarkError("A comparison against Blood SQLite is required")
    section = next(
        (s for s in report["sections"] if s["scope"] == "steady-state"), None
    )
    if not section:
        raise BenchmarkError("No in-memory timings in this report")
    if rows is None:
        rows = max(report["config"]["row_counts"])
    cases = [c for c in section["cases"] if c["rows"] == rows]
    if not cases:
        raise BenchmarkError(f"No measurements at {rows:,} rows")

    reference, candidate = section["engines"]
    ordered = sorted(cases, key=lambda c: c["reference_over_candidate"], reverse=True)
    steps = max(1, ceil(max(abs(log2(c["reference_over_candidate"])) for c in cases)))
    width, start, pitch = 1080, 161, 39
    center, scale = 485, 165 / steps
    bottom = start + len(cases) * pitch
    heading = f"In-memory SQL at {rows:,} events"
    repeats = report["config"]["measurement_pairs"]
    description = (
        f"Median batch time over {repeats} paired runs. The ratio is SQLite time "
        "divided by Blood SQLite time. Bars use a logarithmic scale."
    )
    output = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" '
        f'aria-labelledby="title description" viewBox="0 0 {width} {bottom + 65}" '
        f'width="{width}" height="{bottom + 65}">',
        f'<title id="title">{heading}</title><desc id="description">{description}</desc>',
        '<rect width="100%" height="100%" rx="14" fill="#FAFBFD"/>',
        '<g font-family="Inter, -apple-system, BlinkMacSystemFont, Arial, sans-serif" '
        'style="font-variant-numeric:tabular-nums">',
        label(34, 47, heading, 30, weight=700),
        label(
            34,
            79,
            f"Median milliseconds per batch   ·   {repeats} paired runs   ·   SQLite {reference['version']} vs Blood SQLite",
            18,
            MUTED,
        ),
        label(34, 136, "Workload", 17, MUTED, 600),
        label(center - 14, 117, "SQLite faster", 17, SQLITE, 600, "end"),
        label(center + 14, 117, "Blood faster", 17, BLOOD, 600),
        label(779, 136, "SQLite (ms)", 17, MUTED, 600, "end"),
        label(912, 136, "Blood (ms)", 17, MUTED, 600, "end"),
        label(1040, 136, "Ratio", 17, MUTED, 600, "end"),
        f'<path d="M34 {start - 6}H1046 M34 {bottom + 2}H1046" stroke="#CBD5DF"/>',
    ]
    for i in range(len(ordered)):
        if i % 2:
            output.append(
                f'<rect x="19" y="{start + i * pitch}" width="1042" height="{pitch}" fill="#F0F4F8"/>'
            )
    for step in sorted(set([-steps, -(steps // 2), 0, steps // 2, steps])):
        x = center + scale * step
        color = "#738497" if not step else "#D6E0E9"
        output.append(f'<path d="M{x} {start - 6}V{bottom + 2}" stroke="{color}"/>')
        output.append(label(x, 144, f"{2 ** step:.3g}×", 14, MUTED, anchor="middle"))
    for i, case in enumerate(ordered):
        y = start + i * pitch + 25
        ratio = case["reference_over_candidate"]
        end = center + log2(ratio) * scale
        color = BLOOD if ratio > 1 else SQLITE if ratio < 1 else MUTED
        timings = case["timings"]
        output.append(label(34, y, case["name"]))
        output.append(
            f'<path d="M{center} {y - 6}H{end:.2f}" stroke="{color}" stroke-width="10"/>'
        )
        output.append(f'<circle cx="{end:.2f}" cy="{y - 6}" r="5" fill="{color}"/>')
        for right, engine in [(779, reference), (912, candidate)]:
            ms = timings[engine["label"]]["median_ns"] / 1_000_000
            output.append(label(right, y, f"{ms:.3f}", anchor="end"))
        output.append(
            label(1040, y, f"{ratio:.2f}×", color=color, weight=600, anchor="end")
        )
    output.append(
        label(
            34,
            bottom + 40,
            "Ratio = SQLite time ÷ Blood time. Equal distances from 1× show reciprocal speed ratios.",
            17,
            MUTED,
        )
    )
    output.append("</g></svg>")
    return "\n".join(output) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--rows", type=int, help="event count, defaults to the largest")
    args = parser.parse_args()
    try:
        print(render(read_report(args.report), args.rows), end="")
    except (OSError, ValueError, BenchmarkError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
