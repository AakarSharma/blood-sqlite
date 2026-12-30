"""Repeat file writes or the complete macOS suite with a specified flush policy."""

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import sys
from tempfile import TemporaryDirectory

import run
from verify import verify_report
from workloads import WORKLOAD_VERSION, create_database, make_cases


class FullSyncSQLite(run.Engine):
    def command(self, database, setup):
        if setup is not None:
            raise run.BenchmarkError("Full sync comparison only supports CLI invocations")
        command = super().command(database, setup)
        if database == ":memory:":
            return command
        return [*command[:-1], "-cmd", "PRAGMA fullfsync=ON;", database]


@dataclass(frozen=True)
class BloodSync(run.Engine):
    policy: str = "fsync"

    def command(self, database, setup):
        if setup is not None:
            raise run.BenchmarkError("File sync comparison only supports CLI invocations")
        command = super().command(database, setup)
        if database == ":memory:":
            return command
        return [*command[:-1], "--sync", self.policy, database]


def policy_engines(mode, suite, ordinary, full, binary):
    if mode == "fullfsync":
        reference, policy = full, "full"
    elif mode == "fsync":
        reference, policy = ordinary, "fsync"
    else:
        raise run.BenchmarkError("Unknown file sync comparison")
    label = "blood-sqlite" if suite else f"blood-sqlite-{policy}"
    return reference, BloodSync(label, binary, policy=policy)


def file_cases(scripts):
    return [
        case for case in make_cases(scripts)
        if case.writes and case.database in ("fixture", "new")
    ]


def measure_suite(options, engines):
    reference, candidate = engines
    suite = run.run_suite(options, engines)
    verify_report(suite)
    cli, steady = suite["sections"]
    if cli["engines"][0]["source_id"] != steady["engines"][0]["source_id"]:
        raise run.BenchmarkError("Provide --sqlite-timer built from the same SQLite source as --reference")
    report = {
        "kind": f"macos-{options.mode}-suite",
        "reference_file_arguments": reference.command("data.sqlite", None)[1:],
        "candidate_file_arguments": candidate.command("data.sqlite", None)[1:],
        "benchmark": suite,
    }
    report["payload_sha256"] = run.payload_sha256(report)
    return report


def measure(options):
    if platform.system() != "Darwin":
        raise run.BenchmarkError("This experiment compares macOS flush policies")
    ordinary = run.Engine("sqlite3", run.executable(options.reference), True)
    full = FullSyncSQLite("sqlite3" if options.suite else "sqlite3-fullfsync", ordinary.executable, True)
    binary = run.executable(options.candidate)
    with TemporaryDirectory(prefix="blood-sqlite-policy-") as tmp:
        for engine, expected in [(ordinary, b"0\n"), (full, b"1\n")]:
            result = run.invoke(
                engine, "probe.sqlite", b"PRAGMA fullfsync;\n", Path(tmp),
                options.timeout, "verify SQLite fullfsync",
            )
            run.assert_equal(expected, result.stdout, engine.label)
    engines = policy_engines(options.mode, options.suite, ordinary, full, binary)
    if options.suite:
        return measure_suite(options, engines)
    reference, candidate = engines
    if run.file_hash(candidate.executable) == run.file_hash(reference.executable):
        raise run.BenchmarkError("Expected separate Blood and SQLite binaries")
    scripts = {n: create_database(n) for n in options.rows}
    cases = file_cases(scripts)
    report = {
        "kind": f"macos-{options.mode}-file-writes",
        "started_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": run.source_identity(options.timeout),
        "architecture": platform.machine(),
        "os": platform.system(),
        "config": {
            "warmup_pairs": options.warmups,
            "measurement_pairs": options.runs,
            "row_counts": options.rows,
            "workload_version": WORKLOAD_VERSION,
            "clock": "perf_counter_ns",
            "reference_arguments": reference.command("data.sqlite", None)[1:],
            "candidate_arguments": candidate.command("data.sqlite", None)[1:],
        },
    }
    with TemporaryDirectory(prefix="blood-sqlite-sync-") as tmp:
        root = Path(tmp)
        report["engines"] = [
            run.engine_identity(e, root, options.timeout, identify_sqlite=e.sqlite_cli)
            for e in engines
        ]
        fixtures = run.prepare_fixtures(scripts, ordinary, root, options.timeout)
        report["fixtures"] = [
            {"rows": n, "sha256": f.sha256, "settings": f.pragmas, "state": f.state}
            for n, f in fixtures.items()
        ]
        inputs = run.Inputs(root, fixtures, {}, options.timeout)
        expected = run.preflight(cases, engines, inputs)
        report["cases"] = [
            run.time_case(case, oracle, engines, inputs, options, i)
            for i, (case, oracle) in enumerate(zip(cases, expected))
        ]
        for engine, meta in zip(engines, report["engines"]):
            if run.file_hash(engine.executable) != meta["executable_sha256"]:
                raise run.BenchmarkError("An executable changed during measurement")
    report["payload_sha256"] = run.payload_sha256(report)
    return report


def markdown(report):
    complete = report["kind"].endswith("-suite")
    sqlite_flags = ["-batch", "-bail", "-init", os.devnull]
    if report["kind"] in ("macos-fullfsync-file-writes", "macos-fullfsync-suite"):
        title = "full flushes"
        reference, candidate = "SQLite fullfsync", "Blood full"
        sqlite_flags.extend(["-cmd", "PRAGMA fullfsync=ON;"])
        blood_policy = "full"
        policy = (
            "File-backed SQLite connections run "
            "[`PRAGMA fullfsync=ON`](https://sqlite.org/pragma.html#pragma_fullfsync) "
            "via `-cmd`. CLI timings include that startup work. "
            "File-backed Blood commands pass [`--sync full`](../../../docs/file-format.md#flush-policy) "
            "to request `F_FULLFSYNC` with a fallback to `fsync`. Blood uses full image replacement for commits in this mode."
        )
    elif report["kind"] in ("macos-fsync-file-writes", "macos-fsync-suite"):
        title = "ordinary fsync"
        reference, candidate = "SQLite", "Blood fsync"
        blood_policy = "fsync"
        policy = (
            "SQLite keeps `fullfsync=OFF`. File-backed Blood commands explicitly repeat "
            "the default policy with [`--sync fsync`](../../../docs/file-format.md#flush-policy), requesting "
            "ordinary `fsync` for files and directory changes. Eligible Blood edits can use a rollback journal."
        )
    else:
        raise run.BenchmarkError("Unknown file sync comparison")
    if complete:
        arguments = report["reference_file_arguments"], report["candidate_file_arguments"]
    else:
        arguments = report["config"]["reference_arguments"], report["config"]["candidate_arguments"]
    if arguments != (sqlite_flags + ["data.sqlite"], ["--sync", blood_policy, "data.sqlite"]):
        raise run.BenchmarkError("Recorded file arguments differ from the requested flush policy")
    if complete:
        suite = report["benchmark"]
        cases = [case for section in suite["sections"] for case in section["cases"]]
        faster = sum(case["reference_over_candidate"] > 1 for case in cases)
        return (
            f"# Complete suite with {title} requested on macOS\n\n"
            f"Blood had a lower median in **{faster} of {len(cases)} cases**. "
            f"This is a separate run from the [default comparison](../upstream-m4-pro.md). "
            f"{policy} All in-memory commands stay unchanged. "
            "Each timing was collected again, including reads and in-memory workloads. "
            "The two commit protocols provide different recovery guarantees.\n\n"
            + run.markdown(suite).split("\n\n", 1)[1]
        )
    config = report["config"]
    lines = [
        f"# File writes with {title} requested on macOS",
        "",
        "This separate experiment uses the same SQL, fixtures, alternating engine "
        "order, result checks and file integrity checks as the [default comparison]"
        "(../upstream-m4-pro.md). "
        f"{policy} The two engines still use "
        "different commit protocols. These timings do not establish equal crash safety.",
        "",
        f"SQLite {report['engines'][0]['version']} and Blood on {report['os']} "
        f"{report['architecture']}. Median milliseconds ± median absolute deviation "
        f"across {config['measurement_pairs']} measured pairs after "
        f"{config['warmup_pairs']} warm-ups. Ratios above 1 favor Blood. "
        "Rollback is included as a control without a commit.",
        "",
        f"| File workload | Rows | {reference} | {candidate} | SQLite / Blood |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for case in report["cases"]:
        cells = []
        for engine in report["engines"]:
            timing = case["timings"][engine["label"]]
            cells.append(f"{timing['median_ns']/1e6:.3f} ± {timing['mad_ns']/1e6:.3f}")
        lines.append(
            f"| {case['name']} | {case['rows']:,} | {' | '.join(cells)} | "
            f"{case['reference_over_candidate']:.2f}× |"
        )
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("fullfsync", "fsync"), default="fullfsync")
    parser.add_argument("--suite", action="store_true", help="repeat the complete CLI and in-memory suite")
    parser.add_argument("--sqlite-timer", help="matching timing adapter for --suite")
    parser.add_argument("--blood-compiler", help="record the Blood compiler version for --suite")
    parser.set_defaults(workload_version=WORKLOAD_VERSION, self_test=False, cli_only=False)
    parser.add_argument("--reference", default="build/sqlite-3.55.0/sqlite3")
    parser.add_argument("--candidate", default="build/blood-sqlite")
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--rows", nargs="+", type=int, default=[1000, 5000, 20000, 100000])
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--warmups", type=int, default=4)
    parser.add_argument("--timeout", type=float, default=60.0)
    options = parser.parse_args()
    if not options.suite and (options.sqlite_timer or options.blood_compiler):
        parser.error("--sqlite-timer and --blood-compiler require --suite")
    if (options.runs < 2 or options.warmups < 0 or min(options.rows) < 8
            or len(set(options.rows)) != len(options.rows)
            or not 0 < options.timeout < float("inf") or options.json.exists()):
        parser.error("Use unique sizes ≥ 8, ≥ 2 runs, ≥ 0 warm-ups, positive timeout and a new JSON file")
    try:
        report = measure(options)
        rendered = markdown(report)
        with options.json.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print(rendered, end="")
    except (OSError, run.BenchmarkError) as error:
        sys.exit(f"File benchmark failed — {error}")


if __name__ == "__main__":
    main()
