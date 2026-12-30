"""Correctness-gated, end-to-end CLI benchmarks for Blood SQLite and SQLite."""

import argparse
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
from itertools import zip_longest
import json
import os
from pathlib import Path
import platform
import re
import shutil
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from typing import Dict, List, Optional, Tuple

from workloads import (
    DEFAULT_SIZES,
    MIN_ROWS,
    QUICK_SIZES,
    STATE_SQL,
    WORKLOAD_VERSION,
    WORKLOAD_VERSIONS,
    Case,
    create_database,
    make_cases,
    make_steady_cases,
)


REPO_ROOT = Path(__file__).resolve().parents[1]
TIMER_SOURCE = Path(__file__).resolve().with_name("sqlite_timer.c")
REPORT_VERSION = 2
SQLITE_ID_SQL = (
    b"SELECT sqlite_version(), sqlite_source_id();\nPRAGMA compile_options;\n"
)
INTEGRITY_OK = b"ok\n"
INTEGRITY_SQL = b"PRAGMA integrity_check;\n"
MEMORY_AUDIT_MARKER = b"benchmark-state-begin\n"
MEMORY_AUDIT_SQL = b"SELECT 'benchmark-state-begin';\n" + STATE_SQL
PRAGMA_SQL = b"PRAGMA journal_mode;\nPRAGMA synchronous;\nPRAGMA page_size;\n"


class BenchmarkError(Exception):
    pass


@dataclass(frozen=True)
class Engine:
    label: str
    executable: Path
    sqlite_cli: bool = False

    def command(self, database: str, setup: Optional[Path]):
        command = [str(self.executable)]
        if setup is not None:
            command.extend(["--bench", str(setup)])
        elif self.sqlite_cli:
            command.extend(["-batch", "-bail", "-init", os.devnull])
        return [*command, database]


@dataclass(frozen=True)
class Fixture:
    path: Path
    sha256: str
    pragmas: dict
    state: dict


@dataclass(frozen=True)
class Observation:
    stdout: bytes
    elapsed_ns: int
    state: Optional[bytes] = None


@dataclass(frozen=True)
class Inputs:
    root: Path
    fixtures: Dict[int, Fixture]
    setups: Dict[int, Path]
    timeout: float


@dataclass(frozen=True)
class Section:
    scope: str
    engines: Tuple[Engine, Engine]
    identities: List[dict]
    cases: List[Case]


def executable(command: str) -> Path:
    found = shutil.which(command)
    if found is None:
        raise BenchmarkError(f"Executable not found or not executable: {command}")
    return Path(found).resolve()


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(64 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def describe_bytes(data: bytes) -> dict:
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def describe_output(data: bytes) -> dict:
    return {**describe_bytes(data), "lines": data.count(b"\n")}


def describe_sql(data: bytes) -> dict:
    return {**describe_bytes(data), "statements": data.count(b"\n")}


def payload_sha256(report: dict) -> str:
    payload = {
        name: value for name, value in report.items() if name != "payload_sha256"
    }
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def command_output(command, timeout: float) -> bytes:
    try:
        result = subprocess.run(
            command, capture_output=True, timeout=timeout, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return b""
    return result.stdout if result.returncode == 0 else b""


def source_identity(timeout: float) -> dict:
    git = shutil.which("git")
    revision = None
    dirty = None
    if git is not None:
        base = [git, "-C", str(REPO_ROOT)]
        head = command_output([*base, "rev-parse", "HEAD"], timeout).strip()
        if re.fullmatch(rb"[0-9a-f]{40}|[0-9a-f]{64}", head):
            revision = head.decode("ascii")
            status = command_output(
                [*base, "status", "--porcelain=v1", "--untracked-files=normal"], timeout
            )
            dirty = bool(status)
    return {"git_revision": revision, "working_tree_dirty": dirty}


def blood_toolchain(compiler: str, timeout: float) -> dict:
    output = command_output([str(executable(compiler)), "--version"], timeout)
    match = re.match(
        rb"blood ([0-9]+(?:\.[0-9]+)+)(?: \(#([0-9a-f]+), store vintage #([0-9a-f]+)\))?",
        output,
    )
    if match is None:
        raise BenchmarkError(
            "Could not identify the compiler supplied with --blood-compiler"
        )
    version, revision, store = match.groups()
    return {
        "version": version.decode("ascii"),
        "revision": revision.decode("ascii") if revision else None,
        "store_revision": store.decode("ascii") if store else None,
    }


def c_toolchain(compiler: str, timeout: float) -> dict:
    output = command_output([compiler, "--version"], timeout)
    match = re.match(rb"(Apple clang|clang) version ([0-9]+(?:\.[0-9]+)+)", output)
    if match is not None:
        name, version = match.groups()
        return {"name": name.decode("ascii"), "version": version.decode("ascii")}
    version = command_output([compiler, "-dumpversion"], timeout).strip()
    return {
        "name": "cc",
        "version": version.decode("ascii")
        if re.fullmatch(rb"[0-9]+(?:\.[0-9]+)*", version)
        else None,
    }


def invoke(
    engine: Engine,
    database: str,
    script: bytes,
    workdir: Path,
    timeout: float,
    context: str,
    *,
    setup: Optional[Path] = None,
) -> Observation:
    command = engine.command(database, setup)
    start_ns = perf_counter_ns()
    try:
        process = subprocess.run(
            command,
            input=script,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=workdir,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise BenchmarkError(
            f"{context} timed out after {timeout:g} seconds"
        ) from error
    elapsed_ns = perf_counter_ns() - start_ns
    if process.returncode != 0 or (setup is None and process.stderr):
        detail = process.stderr[:500].decode("utf-8", errors="backslashreplace").strip()
        raise BenchmarkError(
            f"{context} exited with status {process.returncode}\n{detail}".rstrip()
        )
    if setup is not None:
        timing = re.fullmatch(rb"elapsed_ns=([1-9][0-9]*)\n", process.stderr)
        if timing is None:
            raise BenchmarkError(
                f"{context} did not return a valid elapsed_ns timing\n{process.stderr[:500]!r}"
            )
        elapsed_ns = int(timing.group(1))
    return Observation(process.stdout, elapsed_ns)


def assert_equal(expected: bytes, actual: bytes, context: str) -> None:
    if expected == actual:
        return
    for number, (wanted, received) in enumerate(
        zip_longest(
            expected.splitlines(keepends=True), actual.splitlines(keepends=True)
        ),
        start=1,
    ):
        if wanted != received:
            expected_line = (
                repr(wanted[:160]) if wanted is not None else "end of output"
            )
            actual_line = (
                repr(received[:160]) if received is not None else "end of output"
            )
            raise BenchmarkError(
                f"{context} differs at line {number}\nExpected {expected_line}\nReceived {actual_line}"
            )


def sqlite_state(
    reference: Engine, database: Path, timeout: float, context: str
) -> bytes:
    if not database.is_file():
        raise BenchmarkError(f"{context} did not leave a database file")
    checked = invoke(
        reference,
        database.name,
        INTEGRITY_SQL + STATE_SQL,
        database.parent,
        timeout,
        context,
    ).stdout
    if not checked.startswith(INTEGRITY_OK):
        raise BenchmarkError(
            f"{context} failed SQLite integrity_check\n{checked[:500]!r}"
        )
    return checked[len(INTEGRITY_OK) :]


def prepare_fixtures(
    scripts: Dict[int, bytes], reference: Engine, root: Path, timeout: float
) -> Dict[int, Fixture]:
    fixtures = {}
    for rows, script in scripts.items():
        working_dir = root / f"fixture-{rows}"
        working_dir.mkdir()
        database = working_dir / "data.sqlite"
        invoke(
            reference,
            database.name,
            script,
            working_dir,
            timeout,
            f"SQLite fixture creation ({rows} rows)",
        )
        state = sqlite_state(
            reference, database, timeout, f"SQLite fixture validation ({rows} rows)"
        )
        pragma_output = invoke(
            reference,
            database.name,
            PRAGMA_SQL,
            working_dir,
            timeout,
            "SQLite fixture settings",
        ).stdout
        pragma_fields = re.fullmatch(rb"([a-z]+)\n([0-3])\n([0-9]+)\n", pragma_output)
        if pragma_fields is None:
            raise BenchmarkError(
                "Unexpected SQLite journal mode, synchronous setting, or page size"
            )
        journal_mode, synchronous, page_size = pragma_fields.groups()
        fixtures[rows] = Fixture(
            database,
            file_hash(database),
            {
                "journal_mode": journal_mode.decode("ascii"),
                "synchronous": int(synchronous),
                "page_size": int(page_size),
            },
            describe_output(state),
        )
    return fixtures


def run_case(
    case: Case,
    engine: Engine,
    reference: Engine,
    inputs: Inputs,
    phase: str,
) -> Observation:
    size = f" / {case.rows:,} rows" if case.rows is not None else ""
    context = f"{phase} / {case.name}{size} / {engine.label}"
    in_memory = case.database in ("memory", "preloaded")
    audit_memory = phase == "preflight" and in_memory and case.writes
    script = case.script + MEMORY_AUDIT_SQL if audit_memory else case.script
    setup = inputs.setups[case.rows] if case.database == "preloaded" else None
    with TemporaryDirectory(dir=inputs.root) as directory:
        workdir = Path(directory)
        database = workdir / "data.sqlite"
        if case.database == "fixture":
            fixture = inputs.fixtures[case.rows]
            shutil.copyfile(fixture.path, database)

        database_arg = ":memory:" if in_memory else database.name
        result = invoke(
            engine, database_arg, script, workdir, inputs.timeout, context, setup=setup
        )
        if in_memory:
            if not audit_memory:
                return result
            stdout, marker, state = result.stdout.partition(MEMORY_AUDIT_MARKER)
            if not marker:
                raise BenchmarkError(f"{context} did not reach the memory state check")
            return Observation(stdout, result.elapsed_ns, state)

        if not case.writes:
            if not database.is_file() or file_hash(database) != fixture.sha256:
                raise BenchmarkError(f"{context} changed the read-only fixture")
            return result

        state = sqlite_state(
            reference, database, inputs.timeout, f"{context} / SQLite reopen"
        )
        if engine != reference:
            before_reopen = file_hash(database)
            reopened = invoke(
                engine,
                database.name,
                STATE_SQL,
                workdir,
                inputs.timeout,
                f"{context} / candidate reopen",
            )
            assert_equal(state, reopened.stdout, f"{context} / candidate reopen")
            if not database.is_file() or file_hash(database) != before_reopen:
                raise BenchmarkError(
                    f"{context} / candidate reopen changed the read-only database"
                )
        return Observation(result.stdout, result.elapsed_ns, state)


def validate(
    expected: Observation, observed: Observation, context: str, *, check_state: bool
) -> None:
    assert_equal(expected.stdout, observed.stdout, f"{context} / stdout")
    if check_state:
        if expected.state is None or observed.state is None:
            raise BenchmarkError(f"{context} did not return the audited database state")
        assert_equal(expected.state, observed.state, f"{context} / database state")


def preflight(cases, engines, inputs, cli_oracle=None):
    reference, candidate = engines
    expectations = []
    for case in cases:
        expected = run_case(case, reference, reference, inputs, "preflight")
        context = f"preflight / {case.name} / rows={case.rows}"
        if cli_oracle is not None:
            ordinary_script = inputs.setups[case.rows].read_bytes() + case.script
            ordinary_case = replace(case, database="memory", script=ordinary_script)
            oracle_result = run_case(
                ordinary_case, cli_oracle, cli_oracle, inputs, "preflight"
            )
            validate(
                oracle_result,
                expected,
                f"{context} / SQLite adapter",
                check_state=case.writes,
            )
        observed = run_case(case, candidate, reference, inputs, "preflight")
        validate(
            expected,
            observed,
            f"{context} / {candidate.label}",
            check_state=case.writes,
        )
        expectations.append(expected)
    return expectations


def summarize(samples) -> dict:
    center = median(samples)
    return {
        "median_ns": center,
        "mad_ns": median(abs(sample - center) for sample in samples),
        "min_ns": min(samples),
        "max_ns": max(samples),
    }


def time_case(case, expected, engines, inputs, options, case_index) -> dict:
    reference, candidate = engines
    check_state = case.writes and case.database in ("fixture", "new")
    pairs = []
    for pair_index in range(options.warmups + options.runs):
        is_warmup = pair_index < options.warmups
        phase = "warmup" if is_warmup else "measurement"
        repetition = pair_index + 1 if is_warmup else pair_index - options.warmups + 1
        order = engines if (case_index + pair_index) % 2 == 0 else engines[::-1]
        times = {}
        for engine in order:
            result = run_case(case, engine, reference, inputs, phase)
            context = f"{phase} {repetition} / {case.name} / rows={case.rows} / {engine.label}"
            validate(expected, result, context, check_state=check_state)
            times[engine.label] = result.elapsed_ns
        pairs.append(
            {
                "phase": phase,
                "pair": repetition,
                "order": [engine.label for engine in order],
                "ns": times,
            }
        )

    timings = {
        engine.label: summarize(
            [
                pair["ns"][engine.label]
                for pair in pairs
                if pair["phase"] == "measurement"
            ]
        )
        for engine in engines
    }
    return {
        "name": case.name,
        "rows": case.rows,
        "database": case.database,
        "actions": case.actions,
        "sql": describe_sql(case.script),
        "expected_stdout": describe_output(expected.stdout),
        "expected_write_state": describe_output(expected.state)
        if expected.state is not None
        else None,
        "pairs": pairs,
        "timings": timings,
        "reference_over_candidate": timings[reference.label]["median_ns"]
        / timings[candidate.label]["median_ns"],
    }


def engine_identity(
    engine: Engine,
    root: Path,
    timeout: float,
    *,
    identify_sqlite: bool,
    setup: Optional[Path] = None,
) -> dict:
    identity = {
        "label": engine.label,
        "executable_sha256": file_hash(engine.executable),
    }
    if identify_sqlite:
        output = invoke(
            engine,
            ":memory:",
            SQLITE_ID_SQL,
            root,
            timeout,
            f"{engine.label} build information",
            setup=setup,
        ).stdout
        first_line, _, compile_options = output.partition(b"\n")
        fields = re.fullmatch(
            rb"([0-9]+(?:\.[0-9]+){1,3})\|(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [0-9a-z]{20,})",
            first_line,
        )
        if fields is None:
            raise BenchmarkError(
                f"Unexpected SQLite build information from {engine.label}"
            )
        version, source_id = fields.groups()
        compiler = re.search(rb"^COMPILER=([a-zA-Z0-9_.+-]+)$", compile_options, re.M)
        identity.update(
            version=version.decode("ascii"),
            source_id=source_id.decode("ascii"),
            sqlite_compiler=compiler.group(1).decode("ascii") if compiler else None,
        )
    return identity


def sqlite_timer(options, root: Path):
    if options.sqlite_timer is not None:
        return executable(options.sqlite_timer), {
            "built_by_runner": False,
            "compiler": None,
            "source_sha256": None,
        }

    compiler = shutil.which("cc")
    if compiler is None:
        raise BenchmarkError(
            "Steady-state timing needs a C compiler, --sqlite-timer, or --cli-only"
        )
    output = root / "sqlite_timer"
    command = [
        compiler,
        "-std=c11",
        "-O2",
        "-Wall",
        "-Wextra",
        str(TIMER_SOURCE),
        "-lsqlite3",
        "-o",
        str(output),
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, timeout=options.timeout, check=False
        )
    except subprocess.TimeoutExpired as error:
        raise BenchmarkError("Compiling the SQLite timer timed out") from error
    if result.returncode != 0:
        detail = result.stderr[:1000].decode("utf-8", errors="backslashreplace").strip()
        raise BenchmarkError(
            f"Could not build the SQLite timer. Use --sqlite-timer or --cli-only if development headers are unavailable.\n{detail}"
        )
    return output, {
        "built_by_runner": True,
        "compiler": c_toolchain(compiler, options.timeout),
        "source_sha256": file_hash(TIMER_SOURCE),
    }


def steady_section(options, candidate, root, scripts) -> Section:
    timer, timer_build = sqlite_timer(options, root)
    reference_engine = Engine("sqlite-timer-reference", timer)
    candidate_engine = Engine(
        "sqlite-timer-control" if options.self_test else candidate.label,
        timer if options.self_test else candidate.executable,
    )
    empty_setup = root / "empty.sql"
    empty_setup.write_bytes(b"")
    identities = [
        engine_identity(
            reference_engine,
            root,
            options.timeout,
            identify_sqlite=True,
            setup=empty_setup,
        ),
        engine_identity(
            candidate_engine,
            root,
            options.timeout,
            identify_sqlite=options.self_test,
            setup=empty_setup,
        ),
    ]
    identities[0]["adapter_build"] = timer_build
    return Section(
        "steady-state",
        (reference_engine, candidate_engine),
        identities,
        list(make_steady_cases(scripts, options.workload_version)),
    )


def run_suite(options, engines) -> dict:
    reference, candidate = engines
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    source = source_identity(options.timeout)
    toolchain = (
        blood_toolchain(options.blood_compiler, options.timeout)
        if options.blood_compiler
        else None
    )
    scripts = {rows: create_database(rows) for rows in options.rows}
    with TemporaryDirectory(prefix="blood-sqlite-bench-") as directory:
        root = Path(directory)
        identities = [
            engine_identity(
                engine, root, options.timeout, identify_sqlite=engine.sqlite_cli
            )
            for engine in engines
        ]
        if (
            not options.self_test
            and identities[0]["executable_sha256"] == identities[1]["executable_sha256"]
        ):
            raise BenchmarkError(
                "Both executables are identical. Use --self-test to validate the harness with SQLite."
            )
        sections = [
            Section(
                "cli",
                engines,
                identities,
                list(make_cases(scripts, options.workload_version)),
            )
        ]
        setups = {}
        if not options.cli_only:
            sections.append(steady_section(options, candidate, root, scripts))
            for rows, script in scripts.items():
                setup = root / f"setup-{rows}.sql"
                setup.write_bytes(script)
                setups[rows] = setup
        fixtures = prepare_fixtures(scripts, reference, root, options.timeout)
        inputs = Inputs(root, fixtures, setups, options.timeout)
        checked_sections = []
        for section in sections:
            print(
                f"Validating {len(section.cases)} {section.scope} cases against SQLite",
                file=sys.stderr,
            )
            oracle = reference if section.scope == "steady-state" else None
            checked_sections.append(
                (
                    section,
                    preflight(
                        section.cases, section.engines, inputs, cli_oracle=oracle
                    ),
                )
            )

        print(
            f"Running {options.warmups} warm-up and {options.runs} measured pairs per case",
            file=sys.stderr,
        )
        reports = []
        for section, expectations in checked_sections:
            results = []
            for index, (case, expected) in enumerate(zip(section.cases, expectations)):
                if index == 0 or case.rows != section.cases[index - 1].rows:
                    size_label = (
                        "startup baseline"
                        if case.rows is None
                        else f"{case.rows:,} events"
                    )
                    print(f"Timing {section.scope} / {size_label}", file=sys.stderr)
                results.append(
                    time_case(case, expected, section.engines, inputs, options, index)
                )
            for engine, identity in zip(section.engines, section.identities):
                if file_hash(engine.executable) != identity["executable_sha256"]:
                    raise BenchmarkError(
                        f"{engine.label} executable changed during the run"
                    )
            cli_scope = section.scope == "cli"
            reports.append(
                {
                    "scope": section.scope,
                    "clock": "perf_counter_ns" if cli_scope else "engine_monotonic_ns",
                    "timed_work": "CLI launch through captured exit"
                    if cli_scope
                    else "SQL parse, execute, and result formatting",
                    "engines": section.identities,
                    "cases": results,
                }
            )

        fixture_metadata = [
            {
                "rows": rows,
                "bytes": fixture.path.stat().st_size,
                "sha256": fixture.sha256,
                "settings": fixture.pragmas,
                "creation_sql": describe_sql(scripts[rows]),
                "state": fixture.state,
            }
            for rows, fixture in fixtures.items()
        ]
    kernel_release = re.match(r"\d+(?:\.\d+)*", platform.release())
    report = {
        "format_version": REPORT_VERSION,
        "kind": "sqlite-harness-self-test"
        if options.self_test
        else "blood-sqlite-vs-sqlite",
        "started_at_utc": timestamp,
        "source": source,
        "blood_compiler": toolchain,
        "environment": {
            "os": platform.system(),
            "kernel_release": kernel_release.group() if kernel_release else None,
            "architecture": platform.machine(),
            "logical_cpus": os.cpu_count(),
            "python_version": platform.python_version(),
        },
        "config": {
            "row_counts": options.rows,
            "warmup_pairs": options.warmups,
            "measurement_pairs": options.runs,
            "process_timeout_seconds": options.timeout,
            "scopes": [section.scope for section in sections],
            "workload_version": options.workload_version,
        },
        "fixtures": fixture_metadata,
        "sections": reports,
    }
    report["payload_sha256"] = payload_sha256(report)
    return report


def markdown(report: dict) -> str:
    config = report["config"]
    self_test = report["kind"] == "sqlite-harness-self-test"
    title = (
        "SQLite harness self-test" if self_test else "Blood SQLite vs SQLite benchmarks"
    )
    reference_column = "SQLite reference" if self_test else "SQLite"
    candidate_column = "SQLite control" if self_test else "Blood SQLite"
    environment = report["environment"]
    warmup_unit = "pair" if config["warmup_pairs"] == 1 else "pairs"
    measured_unit = "pair" if config["measurement_pairs"] == 1 else "pairs"
    lines = [
        f"# {title}",
        "",
        f"Measured on {environment['os']} {environment['architecture']}. "
        f"Each cell shows median milliseconds ± median absolute deviation over {config['measurement_pairs']} "
        f"measured {measured_unit} after {config['warmup_pairs']} warm-up {warmup_unit}.",
        "",
        "The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.",
    ]
    source = report["source"]
    if source["git_revision"]:
        status = (
            "modified working tree"
            if source["working_tree_dirty"]
            else "clean working tree"
        )
        lines.extend(
            ["", f"Git revision `{source['git_revision'][:12]}` with a {status}."]
        )
    for section in report["sections"]:
        reference, candidate = section["engines"]
        cli_scope = section["scope"] == "cli"
        heading = "CLI wall time" if cli_scope else "Steady-state SQL time"
        implementation = "SQLite CLI" if cli_scope else "SQLite library"
        scope = (
            "Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit "
            "checks run outside the clock. File cases use the operating system's normal cache."
            if cli_scope
            else "Each sample times SQL parsing, execution and output formatting against a populated in-memory "
            "database. Process startup, data loading and flushing stdout run outside the clock."
        )
        lines.extend(
            [
                "",
                f"## {heading}",
                "",
                f"{implementation} {reference['version']} (`{reference['executable_sha256'][:12]}`) and "
                f"{candidate_column} (`{candidate['executable_sha256'][:12]}`). {scope}",
                "",
                f"| Workload | Events | {reference_column} (ms) | {candidate_column} (ms) | Ratio |",
                "| --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for case in section["cases"]:
            rows = f"{case['rows']:,}" if case["rows"] is not None else "—"
            timings = case["timings"]
            cells = [
                f"{timings[label]['median_ns'] / 1_000_000:.3f} ± {timings[label]['mad_ns'] / 1_000_000:.3f}"
                for label in (reference["label"], candidate["label"])
            ]
            lines.append(
                f"| {case['name']} | {rows} | {' | '.join(cells)} | {case['reference_over_candidate']:.2f}× |"
            )
    return "\n".join(lines) + "\n"


def options_from(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reference",
        default="sqlite3",
        help="SQLite CLI executable (default: sqlite3 from PATH)",
    )
    parser.add_argument(
        "--candidate", help="candidate executable (default: build/blood-sqlite)"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="compare SQLite CLIs and label the run as a self-test",
    )
    parser.add_argument(
        "--cli-only", action="store_true", help="measure CLI invocations only"
    )
    parser.add_argument(
        "--sqlite-timer",
        help="prebuilt SQLite C timing adapter (default: compile the bundled adapter using cc)",
    )
    parser.add_argument(
        "--blood-compiler",
        help="record the version of the Blood compiler used to build the candidate",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="default to 128 and 1,024 rows, 1 warm-up pair and 4 measured pairs",
    )
    parser.add_argument(
        "--rows",
        type=int,
        nargs="+",
        help="unique event counts (default: 1000 5000 20000)",
    )
    parser.add_argument(
        "--workload-version",
        type=int,
        choices=WORKLOAD_VERSIONS,
        default=WORKLOAD_VERSION,
        help=f"workload set (default: {WORKLOAD_VERSION})",
    )
    parser.add_argument(
        "--runs", type=int, help="number of measured pairs per case (default: 6)"
    )
    parser.add_argument(
        "--warmups", type=int, help="number of warm-up pairs per case (default: 2)"
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=60.0,
        help="per-process timeout in seconds (default: 60)",
    )
    parser.add_argument(
        "--json",
        type=Path,
        metavar="NEW_FILE",
        help="write the complete run and raw timings to a new JSON file",
    )
    options = parser.parse_args(argv)

    if options.rows is None:
        options.rows = QUICK_SIZES if options.quick else DEFAULT_SIZES
    if len(set(options.rows)) != len(options.rows) or any(
        rows < MIN_ROWS for rows in options.rows
    ):
        parser.error(f"--rows requires unique integers of at least {MIN_ROWS}")
    if options.runs is None:
        options.runs = 4 if options.quick else 6
    if options.warmups is None:
        options.warmups = 1 if options.quick else 2
    if (
        options.runs < 2
        or options.warmups < 0
        or not 0 < options.timeout < float("inf")
    ):
        parser.error(
            "--runs must be at least 2, --warmups at least 0, and --timeout positive and finite"
        )
    if options.json and options.json.exists():
        parser.error("--json requires a new output file")
    if options.cli_only and options.sqlite_timer:
        parser.error("--cli-only and --sqlite-timer cannot be combined")
    return options


def main(argv=None) -> int:
    options = options_from(argv)
    try:
        reference = Engine(
            "sqlite-reference" if options.self_test else "sqlite3",
            executable(options.reference),
            sqlite_cli=True,
        )
        candidate_command = options.candidate or (
            options.reference
            if options.self_test
            else str(REPO_ROOT / "build" / "blood-sqlite")
        )
        candidate = Engine(
            "sqlite-control" if options.self_test else "blood-sqlite",
            executable(candidate_command),
            sqlite_cli=options.self_test,
        )
        report = run_suite(options, (reference, candidate))
        if options.json is not None:
            with options.json.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2)
                stream.write("\n")
        print(markdown(report), end="")
    except (BenchmarkError, OSError) as error:
        print(f"Benchmark failed — {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
