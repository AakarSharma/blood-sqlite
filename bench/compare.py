"""Compare two verified runs of the same benchmark against the same SQLite build."""

import argparse
from pathlib import Path
import sys

from run import BenchmarkError
from verify import read_report, require, verify_report


def checked_sections(before, after):
    for report in (before, after):
        verify_report(report)
        require(report["kind"] == "blood-sqlite-vs-sqlite", "Expected a Blood comparison")
        source = report["source"]
        require(source["git_revision"] and source["working_tree_dirty"] is False,
                "A clean Git revision is required for each run")
        require(report["blood_compiler"], "Missing Blood compiler")
    for key in ("config", "environment", "fixtures", "blood_compiler"):
        require(before[key] == after[key], f"Benchmark {key} changed")
    for previous, current in zip(before["sections"], after["sections"]):
        require(previous["scope"] == current["scope"], "Timing scopes differ")
        require(previous["engines"][0] == current["engines"][0], "SQLite reference changed")
        for a, b in zip(previous["cases"], current["cases"]):
            for key in ("name", "rows", "sql", "actions", "expected_stdout", "expected_write_state"):
                require(a[key] == b[key], f"{a['name']} differs in {key}")
        yield previous, current


def median_ms(case, engine):
    return case["timings"][engine["label"]]["median_ns"] / 1e6


def markdown(before, after):
    older, newer = [r["source"]["git_revision"] for r in (before, after)]
    lines = [
        "# Blood performance across revisions",
        "",
        f"Earlier build `{older}` and current build `{newer}`.",
        "The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. "
        "The timings are milliseconds per batch. Both runs include their own SQLite "
        "measurements so changes in machine load are visible.",
        "",
        "The change column divides the earlier Blood median by the current Blood "
        "median. A ratio above 1 means the current build took less time. The final "
        "column counts measured pairs in the current run where Blood took less time "
        "than SQLite. Small differences may be noise.",
    ]
    for previous, current in checked_sections(before, after):
        title = "CLI wall time" if current["scope"] == "cli" else "In-memory SQL time"
        ref, candidate = current["engines"]
        earlier = previous["engines"][1]
        runs = after["config"]["measurement_pairs"]
        improved = sum(
            median_ms(a, earlier) > median_ms(b, candidate)
            for a, b in zip(previous["cases"], current["cases"])
        )
        lines.extend([
            "", f"## {title}", "",
            f"Blood's median fell in {improved} of {len(current['cases'])} cases.", "",
            "| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ])
        for a, b in zip(previous["cases"], current["cases"]):
            rows = f"{b['rows']:,}" if b["rows"] else "—"
            old, new = median_ms(a, earlier), median_ms(b, candidate)
            wins = sum(
                pair["ns"][candidate["label"]] < pair["ns"][ref["label"]]
                for pair in b["pairs"] if pair["phase"] == "measurement"
            )
            lines.append(
                f"| {b['name']} | {rows} | {old:.3f} | {new:.3f} | {old/new:.2f}× | "
                f"{median_ms(a, ref):.3f} | {median_ms(b, ref):.3f} | {wins}/{runs} |"
            )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        print(markdown(read_report(args.before), read_report(args.after)), end="")
    except (OSError, BenchmarkError, ValueError) as error:
        sys.exit(f"Comparison failed — {error}")
