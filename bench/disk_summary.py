"""Recompute paired uncertainty for file commits in a saved main suite."""

import argparse
from pathlib import Path

from commits import paired_interval
from verify import BenchmarkError, read_report, require, verify_report


def summarize_case(case, labels):
    pairs = [p for p in case["pairs"] if p["phase"] == "measurement"]
    require(len(pairs) >= 20 and len(pairs) % 2 == 0, "need an even count of at least 20 measured pairs")
    for i in range(0, len(pairs), 2):
        require(pairs[i]["order"] == pairs[i + 1]["order"][::-1], "unbalanced pair block")
    x, y = ([p["ns"][label] for p in pairs] for label in labels)
    wins = sum(a > b for a, b in zip(x, y))
    losses = sum(a < b for a, b in zip(x, y))
    seed = f"file-commits:{case['rows']}:{case['name']}"
    return paired_interval(x, y, seed), (wins, len(pairs) - wins - losses, losses)


def markdown(report):
    verify_report(report)
    cli = next(s for s in report["sections"] if s["scope"] == "cli")
    labels = [e["label"] for e in cli["engines"]]
    rows = []
    ahead = behind = 0
    for case in cli["cases"]:
        if case["database"] not in ("fixture", "new") or not case["actions"].get("commits"):
            continue
        (low, high), (wins, ties, losses) = summarize_case(case, labels)
        ahead += low > 1
        behind += high < 1
        a, b = [case["timings"][label]["median_ns"] / 1e6 for label in labels]
        rows.append(
            f"| {case['rows']:,} | {case['name']} | {a:.3f} | {b:.3f} | "
            f"{case['reference_over_candidate']:.3f}× | {low:.3f} to {high:.3f} | {wins}/{ties}/{losses} |"
        )
    require(rows, "no file commit cases found")
    return "\n".join([
        f"Of {len(rows)} intervals, {ahead} favor `{labels[1]}`, {behind} favor `{labels[0]}` "
        f"and {len(rows) - ahead - behind} include parity.",
        "",
        f"| Events | Workload | {labels[0]} (ms) | {labels[1]} (ms) | Ratio | 95% interval | W/T/L |",
        "| ---: | --- | ---: | ---: | ---: | ---: | ---: |",
        *rows,
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="JSON from run.py with 20 or more measured pairs")
    options = parser.parse_args()
    try:
        print(markdown(read_report(options.report)))
    except (BenchmarkError, OSError, ValueError) as error:
        parser.error(str(error))
