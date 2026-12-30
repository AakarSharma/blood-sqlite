"""Measure peak resident memory in a separate macOS CLI run."""

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import re
from statistics import median
import sys
from tempfile import TemporaryDirectory

import run
from workloads import create_database, make_cases, MIN_ROWS, WORKLOAD_VERSION


@dataclass(frozen=True)
class MeteredEngine(run.Engine):
    log: Path = None

    def command(self, database, setup):
        command = super().command(database, setup)
        if self.log.exists():
            # Reopening a file for validation must leave the original measurement intact.
            return command
        return ["/usr/bin/time", "-l", "-o", str(self.log), *command]


def peak_rss(log):
    match = re.search(r"^\s*(\d+)\s+maximum resident set size\s*$", log, re.M)
    if not match or int(match[1]) == 0:
        raise run.BenchmarkError("Missing maximum resident set size from macOS time")
    return int(match[1])


def measure(options):
    if platform.system() != "Darwin":
        raise run.BenchmarkError("This experiment uses the macOS time -l format")
    reference = run.Engine("sqlite3", run.executable(options.reference), True)
    candidate = run.Engine("blood-sqlite", run.executable(options.candidate))
    engines = (reference, candidate)
    scripts = {options.rows: create_database(options.rows)}
    cases = list(make_cases(scripts))
    report = {
        "kind": "macos-cli-peak-rss",
        "started_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": run.source_identity(options.timeout),
        "os": platform.system(),
        "architecture": platform.machine(),
        "workload_version": WORKLOAD_VERSION,
        "rows": options.rows,
        "runs": options.runs,
        "cases": [],
    }
    with TemporaryDirectory(prefix="blood-sqlite-rss-") as tmp:
        root = Path(tmp)
        report["engines"] = [
            run.engine_identity(e, root, options.timeout, identify_sqlite=e.sqlite_cli)
            for e in engines
        ]
        hashes = [meta["executable_sha256"] for meta in report["engines"]]
        if hashes[0] == hashes[1]:
            raise run.BenchmarkError("Expected separate Blood and SQLite binaries")
        fixtures = run.prepare_fixtures(scripts, reference, root, options.timeout)
        report["fixture_sha256"] = fixtures[options.rows].sha256
        inputs = run.Inputs(root, fixtures, {}, options.timeout)
        expected = run.preflight(cases, engines, inputs)
        for i, (case, oracle) in enumerate(zip(cases, expected)):
            samples = []
            for j in range(options.runs):
                order = engines if (i + j) % 2 == 0 else engines[::-1]
                rss = {}
                for e in order:
                    log = root / f"rss-{i}-{j}-{e.label}.txt"
                    meter = MeteredEngine(e.label, e.executable, e.sqlite_cli, log)
                    result = run.run_case(case, meter, reference, inputs, "peak RSS")
                    run.validate(
                        oracle, result, case.name,
                        check_state=case.writes and case.database != "memory",
                    )
                    rss[e.label] = peak_rss(log.read_text())
                samples.append({"order": list(rss), "bytes": rss})
            report["cases"].append({
                "name": case.name,
                "rows": case.rows,
                "sql": run.describe_sql(case.script),
                "expected_stdout": run.describe_output(oracle.stdout),
                "samples": samples,
            })
        if hashes != [run.file_hash(e.executable) for e in engines]:
            raise run.BenchmarkError("An executable changed during measurement")
    report["payload_sha256"] = run.payload_sha256(report)
    return report


def markdown(report):
    lines = [
        "# Peak resident memory",
        "",
        f"Separate macOS CLI run at {report['rows']:,} events against "
        f"SQLite {report['engines'][0]['version']}. Each value is the median "
        f"of {report['runs']} peak resident set sizes in MiB, measured with "
        "`/usr/bin/time -l` after the normal correctness preflight. "
        "One fresh process runs each workload, with alternating order. "
        "RSS includes the runtime, executable pages, input, data and output buffers. "
        "This measures the entire CLI process. File reopens for verification "
        "run separately. These samples do not enter the latency reports.",
        "",
        "| CLI workload | SQLite (MiB) | Blood (MiB) |",
        "| --- | ---: | ---: |",
    ]
    for case in report["cases"]:
        values = [
            median(pair["bytes"][engine["label"]] for pair in case["samples"])
            for engine in report["engines"]
        ]
        lines.append(f"| {case['name']} | {values[0]/2**20:.2f} | {values[1]/2**20:.2f} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", default="build/sqlite-3.55.0/sqlite3")
    parser.add_argument("--candidate", default="build/blood-sqlite")
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--rows", type=int, default=100000)
    parser.add_argument("--runs", type=int, default=6)
    parser.add_argument("--timeout", type=float, default=60.0)
    options = parser.parse_args()
    if (options.runs < 2 or options.rows < MIN_ROWS or options.json.exists()
            or not 0 < options.timeout < float("inf")):
        parser.error("Use at least two runs, ≥ 8 rows, a positive timeout and a new JSON file")
    try:
        report = measure(options)
        with options.json.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print(markdown(report), end="")
    except (OSError, run.BenchmarkError) as error:
        sys.exit(f"Memory measurement failed — {error}")


if __name__ == "__main__":
    main()
