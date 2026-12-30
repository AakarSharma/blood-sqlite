"""Verify a raw benchmark report without rerunning its measurements."""

import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from run import (
    REPORT_VERSION,
    TIMER_SOURCE,
    BenchmarkError,
    Engine,
    Inputs,
    describe_output,
    describe_sql,
    executable,
    file_hash,
    payload_sha256,
    prepare_fixtures,
    run_case,
    summarize,
)
from workloads import (
    BASE_WORKLOAD_VERSION,
    MIN_ROWS,
    TEAM_COUNT,
    WORKLOAD_VERSIONS,
    create_database,
    make_cases,
    make_steady_cases,
)


SHA256 = re.compile(r"[0-9a-f]{64}")
SOURCE_ID = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [0-9a-z]{20,}")
VERSION = re.compile(r"[0-9]+(?:\.[0-9]+)*")
SAFE_WORD = re.compile(r"[a-zA-Z0-9_.+-]+")
SCOPE_FIELDS = {
    "cli": ("perf_counter_ns", "CLI launch through captured exit"),
    "steady-state": (
        "engine_monotonic_ns",
        "SQL parse, execute, and result formatting",
    ),
}


def require(condition, context):
    if not condition:
        raise BenchmarkError(context)


def has_fields(value, *names):
    return isinstance(value, dict) and set(value) == set(names)


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


def configured_workload_version(config):
    version = config.get("workload_version", BASE_WORKLOAD_VERSION)
    require(
        type(version) is int and version in WORKLOAD_VERSIONS,
        "Unsupported workload version",
    )
    return version


def unique_fields(items):
    obj = {}
    for key, value in items:
        require(key not in obj, f"Duplicate JSON field {key!r}")
        obj[key] = value
    return obj


def invalid_constant(value):
    raise BenchmarkError(f"Unexpected JSON number {value}")


def read_report(path: Path, expected_sha256=None):
    data = path.read_bytes()
    if expected_sha256 is not None:
        actual = hashlib.sha256(data).hexdigest()
        require(
            actual == expected_sha256, "Report file does not match the supplied SHA-256"
        )
    return json.loads(
        data, object_pairs_hook=unique_fields, parse_constant=invalid_constant
    )


def check_output(digest, context):
    require(has_fields(digest, "bytes", "sha256", "lines"), f"{context} is incomplete")
    require(matches(SHA256, digest["sha256"]), f"{context} has an invalid SHA-256")
    size, lines = digest["bytes"], digest["lines"]
    require(
        integer(size) and integer(lines) and lines <= size,
        f"{context} has invalid output counts",
    )
    if size == 0:
        require(
            digest == describe_output(b""),
            f"{context} has an invalid empty-output digest",
        )
    else:
        require(lines > 0, f"{context} is missing line endings")


def check_provenance(report):
    source = report["source"]
    require(
        has_fields(source, "git_revision", "working_tree_dirty"),
        "Missing Git provenance",
    )
    revision, dirty = source["git_revision"], source["working_tree_dirty"]
    require(
        (revision is None and dirty is None)
        or (
            matches(re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}"), revision)
            and type(dirty) is bool
        ),
        "Invalid Git provenance",
    )
    environment = report["environment"]
    require(
        has_fields(
            environment,
            "os",
            "kernel_release",
            "architecture",
            "logical_cpus",
            "python_version",
        ),
        "Missing environment metadata",
    )
    require(
        matches(SAFE_WORD, environment["os"])
        and matches(SAFE_WORD, environment["architecture"]),
        "Invalid platform metadata",
    )
    require(matches(VERSION, environment["python_version"]), "Invalid Python version")
    for key, valid in (
        ("kernel_release", matches(VERSION, environment["kernel_release"])),
        ("logical_cpus", integer(environment["logical_cpus"], 1)),
    ):
        require(environment[key] is None or valid, f"Invalid {key} metadata")
    require(
        matches(
            re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00"),
            report["started_at_utc"],
        ),
        "Invalid start timestamp",
    )
    compiler = report["blood_compiler"]
    if compiler is not None:
        require(
            has_fields(compiler, "version", "revision", "store_revision"),
            "Missing Blood compiler metadata",
        )
        require(matches(VERSION, compiler["version"]), "Invalid Blood compiler version")
        for key in ("revision", "store_revision"):
            require(
                compiler[key] is None
                or matches(re.compile(r"[0-9a-f]+"), compiler[key]),
                f"Invalid Blood compiler {key}",
            )


def check_engines(section, self_test):
    scope = section["scope"]
    engines = section["engines"]
    if scope == "cli":
        labels = (
            ["sqlite-reference", "sqlite-control"]
            if self_test
            else ["sqlite3", "blood-sqlite"]
        )
    else:
        labels = [
            "sqlite-timer-reference",
            "sqlite-timer-control" if self_test else "blood-sqlite",
        ]
    require(
        isinstance(engines, list) and len(engines) == 2, f"Missing engines in {scope}"
    )
    for index, (engine, label) in enumerate(zip(engines, labels)):
        sqlite_engine = index == 0 or self_test
        adapter = scope == "steady-state" and index == 0
        fields = ["label", "executable_sha256"]
        if sqlite_engine:
            fields.extend(["version", "source_id", "sqlite_compiler"])
        if adapter:
            fields.append("adapter_build")
        require(
            has_fields(engine, *fields) and engine["label"] == label,
            f"Invalid engine identity in {scope}",
        )
        require(
            matches(SHA256, engine["executable_sha256"]),
            f"Invalid executable digest for {label}",
        )
        if sqlite_engine:
            require(
                matches(VERSION, engine["version"])
                and matches(SOURCE_ID, engine["source_id"]),
                f"Invalid SQLite build identity for {label}",
            )
            compiler = engine["sqlite_compiler"]
            require(
                compiler is None or matches(SAFE_WORD, compiler),
                f"Invalid compiler metadata for {label}",
            )
        if adapter:
            build = engine["adapter_build"]
            require(
                has_fields(build, "built_by_runner", "compiler", "source_sha256"),
                "Missing C adapter build metadata",
            )
            require(
                type(build["built_by_runner"]) is bool, "Invalid C adapter build flag"
            )
            compiler = build["compiler"]
            if build["built_by_runner"]:
                require(
                    build["source_sha256"] == file_hash(TIMER_SOURCE),
                    "C adapter source digest differs from this checkout",
                )
                require(
                    has_fields(compiler, "name", "version"),
                    "Missing C adapter compiler metadata",
                )
                require(
                    compiler["name"] in ("Apple clang", "clang", "cc"),
                    "Invalid C adapter compiler name",
                )
                require(
                    compiler["version"] is None
                    or matches(VERSION, compiler["version"]),
                    "Invalid C adapter compiler version",
                )
            else:
                require(
                    compiler is None and build["source_sha256"] is None,
                    "Unexpected metadata for prebuilt C adapter",
                )
    return labels


def check_fixture(item, rows, script):
    context = f"Fixture {rows} rows"
    require(
        has_fields(
            item, "rows", "bytes", "sha256", "settings", "creation_sql", "state"
        ),
        f"{context} is incomplete",
    )
    require(
        item["rows"] == rows and item["creation_sql"] == describe_sql(script),
        f"{context} creation SQL differs",
    )
    require(matches(SHA256, item["sha256"]), f"{context} has an invalid file digest")
    settings = item["settings"]
    require(
        has_fields(settings, "journal_mode", "synchronous", "page_size"),
        f"{context} settings are incomplete",
    )
    page_size = settings["page_size"]
    require(
        integer(page_size, 512)
        and page_size <= 65536
        and page_size & (page_size - 1) == 0,
        f"{context} has an invalid page size",
    )
    require(
        settings["journal_mode"]
        in ("delete", "truncate", "persist", "memory", "wal", "off"),
        f"{context} has an invalid journal mode",
    )
    require(
        integer(settings["synchronous"]) and settings["synchronous"] <= 3,
        f"{context} has an invalid synchronous setting",
    )
    require(
        integer(item["bytes"], page_size) and item["bytes"] % page_size == 0,
        f"{context} has an invalid file size",
    )
    check_output(item["state"], f"{context} state")
    require(
        item["state"]["lines"] == rows + TEAM_COUNT,
        f"{context} has an invalid state row count",
    )


def check_case(item, case, labels, warmups, runs, case_index):
    context = f"{case.name} ({case.rows} rows)"
    require(
        has_fields(
            item,
            "name",
            "rows",
            "database",
            "actions",
            "sql",
            "expected_stdout",
            "expected_write_state",
            "pairs",
            "timings",
            "reference_over_candidate",
        ),
        f"{context} is incomplete",
    )
    require(
        (item["name"], item["rows"], item["database"], item["actions"])
        == (case.name, case.rows, case.database, case.actions),
        f"{context} workload identity or operation counts differ",
    )
    require(
        item["sql"] == describe_sql(case.script),
        f"{context} SQL digest or statement count differs",
    )
    check_output(item["expected_stdout"], f"{context} stdout")
    state = item["expected_write_state"]
    if case.writes:
        check_output(state, f"{context} write state")
        rows = case.rows + TEAM_COUNT
        if case.database in ("fixture", "preloaded") and not case.actions.get(
            "rollbacks"
        ):
            rows += case.actions.get("events_inserted", 0) - case.actions.get(
                "events_deleted", 0
            )
        require(
            state["lines"] == rows, f"{context} write state has an invalid row count"
        )
    else:
        require(state is None, f"{context} unexpectedly records write state")

    pairs = item["pairs"]
    require(
        isinstance(pairs, list) and len(pairs) == warmups + runs,
        f"{context} pair count differs",
    )
    measured = {label: [] for label in labels}
    for index, pair in enumerate(pairs):
        label_order = labels if (case_index + index) % 2 == 0 else labels[::-1]
        phase = "warmup" if index < warmups else "measurement"
        number = index + 1 if index < warmups else index - warmups + 1
        require(
            has_fields(pair, "phase", "pair", "order", "ns"),
            f"{context} pair {index + 1} is incomplete",
        )
        require(
            (pair["phase"], pair["pair"], pair["order"])
            == (phase, number, label_order),
            f"{context} pair {index + 1} has an invalid phase, number, or order",
        )
        require(
            has_fields(pair["ns"], *labels),
            f"{context} pair {index + 1} is missing an engine sample",
        )
        for label in labels:
            elapsed = pair["ns"][label]
            require(
                integer(elapsed, 1),
                f"{context} pair {index + 1} has an invalid {label} duration",
            )
            if index >= warmups:
                measured[label].append(elapsed)

    timings = {label: summarize(measured[label]) for label in labels}
    require(
        item["timings"] == timings,
        f"{context} statistics differ from the measured pairs",
    )
    ratio = timings[labels[0]]["median_ns"] / timings[labels[1]]["median_ns"]
    require(
        item["reference_over_candidate"] == ratio, f"{context} median ratio differs"
    )


def verify_report(report) -> dict:
    require(
        has_fields(
            report,
            "format_version",
            "kind",
            "started_at_utc",
            "source",
            "blood_compiler",
            "environment",
            "config",
            "fixtures",
            "sections",
            "payload_sha256",
        ),
        "Report fields are missing or unexpected",
    )
    require(
        report["format_version"] == REPORT_VERSION,
        f"Unsupported report format {report['format_version']!r}",
    )
    require(
        report["kind"] in ("sqlite-harness-self-test", "blood-sqlite-vs-sqlite"),
        "Invalid report kind",
    )
    require(
        report["payload_sha256"] == payload_sha256(report),
        "Report payload checksum differs",
    )
    check_provenance(report)

    config = report["config"]
    version_field = (
        ("workload_version",)
        if isinstance(config, dict) and "workload_version" in config
        else ()
    )
    require(
        has_fields(
            config,
            "row_counts",
            "warmup_pairs",
            "measurement_pairs",
            "process_timeout_seconds",
            "scopes",
            *version_field,
        ),
        "Report configuration is incomplete",
    )
    workload_version = configured_workload_version(config)
    rows, warmups, runs, scopes = (
        config[key]
        for key in ("row_counts", "warmup_pairs", "measurement_pairs", "scopes")
    )
    require(
        isinstance(rows, (list, tuple))
        and rows
        and all(integer(size, MIN_ROWS) for size in rows),
        "Invalid dataset sizes",
    )
    require(len(set(rows)) == len(rows), "Duplicate dataset sizes")
    require(integer(warmups) and integer(runs, 2), "Invalid pair counts")
    timeout = config["process_timeout_seconds"]
    require(
        type(timeout) in (float, int) and 0 < timeout < float("inf"),
        "Invalid process timeout",
    )
    require(
        scopes in (["cli"], ["cli", "steady-state"]),
        "Missing or out-of-order timing scopes",
    )
    require(
        isinstance(report["fixtures"], list) and len(report["fixtures"]) == len(rows),
        "Missing or unexpected fixture metadata",
    )
    require(
        isinstance(report["sections"], list) and len(report["sections"]) == len(scopes),
        "Missing or unexpected timing sections",
    )

    scripts = {size: create_database(size) for size in rows}
    for item, (size, script) in zip(report["fixtures"], scripts.items()):
        check_fixture(item, size, script)

    self_test = report["kind"] == "sqlite-harness-self-test"
    count = 0
    cli_candidate_sha = None
    for section, scope in zip(report["sections"], scopes):
        require(
            has_fields(section, "scope", "clock", "timed_work", "engines", "cases"),
            f"Incomplete {scope} section",
        )
        require(
            section["scope"] == scope
            and (section["clock"], section["timed_work"]) == SCOPE_FIELDS[scope],
            f"Timing method differs for {scope}",
        )
        labels = check_engines(section, self_test)
        candidate_sha = section["engines"][1]["executable_sha256"]
        if not self_test:
            require(
                section["engines"][0]["executable_sha256"] != candidate_sha,
                f"Identical engines recorded for {scope}",
            )
            require(
                cli_candidate_sha is None or cli_candidate_sha == candidate_sha,
                "Candidate executable differs between scopes",
            )
            cli_candidate_sha = candidate_sha
        cases = list(
            make_cases(scripts, workload_version)
            if scope == "cli"
            else make_steady_cases(scripts, workload_version)
        )
        require(
            isinstance(section["cases"], list) and len(section["cases"]) == len(cases),
            f"Missing or unexpected cases in {scope}",
        )
        for index, (item, case) in enumerate(zip(section["cases"], cases)):
            check_case(item, case, labels, warmups, runs, index)
        count += len(cases)
    return {
        "cases": count,
        "warmup_pairs": warmups * count,
        "measured_pairs": runs * count,
    }


def verify_live(report, sqlite, *, exact_fixtures=False, timeout=None):
    reference = Engine("live-sqlite", executable(sqlite), sqlite_cli=True)
    config = report["config"]
    workload_version = configured_workload_version(config)
    timeout = timeout or config["process_timeout_seconds"]
    scripts = {rows: create_database(rows) for rows in config["row_counts"]}
    with TemporaryDirectory(prefix="blood-bench-verify-") as directory:
        root = Path(directory)
        fixtures = prepare_fixtures(scripts, reference, root, timeout)
        for item in report["fixtures"]:
            fixture = fixtures[item["rows"]]
            require(
                item["state"] == fixture.state,
                f"Live fixture state digest differs for {item['rows']} rows",
            )
            if exact_fixtures:
                require(
                    (item["sha256"], item["bytes"], item["settings"])
                    == (fixture.sha256, fixture.path.stat().st_size, fixture.pragmas),
                    f"Live fixture bytes or settings differ for {item['rows']} rows",
                )
        inputs = Inputs(root, fixtures, {}, timeout)
        for section in report["sections"]:
            cli = section["scope"] == "cli"
            cases = (
                make_cases(scripts, workload_version)
                if cli
                else make_steady_cases(scripts, workload_version)
            )
            for item, case in zip(section["cases"], cases):
                replay = (
                    case
                    if cli
                    else replace(
                        case, database="memory", script=scripts[case.rows] + case.script
                    )
                )
                result = run_case(replay, reference, reference, inputs, "preflight")
                context = f"{section['scope']} / {case.name} / {case.rows} rows"
                require(
                    item["expected_stdout"] == describe_output(result.stdout),
                    f"Live stdout digest differs for {context}",
                )
                state = (
                    describe_output(result.state) if result.state is not None else None
                )
                require(
                    item["expected_write_state"] == state,
                    f"Live write state digest differs for {context}",
                )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="raw benchmark JSON file")
    parser.add_argument(
        "--live",
        action="store_true",
        help="replay fixture and workload output checks with native SQLite",
    )
    parser.add_argument(
        "--reference",
        default="sqlite3",
        help="SQLite CLI executable for live verification",
    )
    parser.add_argument(
        "--exact-fixtures",
        action="store_true",
        help="require identical fixture file bytes and settings in live mode",
    )
    parser.add_argument(
        "--sha256",
        type=str.lower,
        help="expected SHA-256 for the complete report file from a trusted source",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        help="override the per-process live verification timeout",
    )
    options = parser.parse_args(argv)
    if options.exact_fixtures and not options.live:
        parser.error("--exact-fixtures requires --live")
    if options.sha256 is not None and not matches(SHA256, options.sha256):
        parser.error("--sha256 requires a 64-digit hexadecimal digest")
    if options.timeout is not None and not 0 < options.timeout < float("inf"):
        parser.error("--timeout must be positive and finite")
    try:
        report = read_report(options.report, options.sha256)
        verified = verify_report(report)
        if options.live:
            verify_live(
                report,
                options.reference,
                exact_fixtures=options.exact_fixtures,
                timeout=options.timeout,
            )
    except (BenchmarkError, OSError, ValueError, TypeError) as error:
        print(f"Verification failed — {error}", file=sys.stderr)
        return 1
    print(
        f"Verified {verified['cases']} cases, {verified['measured_pairs']} measured pairs "
        f"and {verified['warmup_pairs']} warm-up pairs."
    )
    if options.live:
        print("Native SQLite matched the recorded output and state digests.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
