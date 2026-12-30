"""Independent two-CLI disk commit experiment. See commits.md for the protocol."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import platform
from random import Random
import re
import shutil
from statistics import median
import sys
from tempfile import TemporaryDirectory

import commit_cases as jobs
import run
from verify import (
    SHA256, VERSION, BenchmarkError, check_engines, check_provenance, has_fields,
    integer, matches, read_report, require,
)


LABELS = ("sqlite3", "blood-sqlite")
DATABASE = "data.sqlite"
DRAWS = 5000
DEFAULT_SEED = 730921
FORMAT = 1
SOURCES = ("commits.py", "commit_cases.py", "run.py", "verify.py")


def schedule(names, seed, warmups, runs):
    """Balance first position within each adjacent block, then reshuffle workloads."""
    for phase, count in (("warmup", warmups), ("measurement", runs)):
        rng = Random(f"commit-order:{seed}:{phase}")
        for block in range(count // 2):
            order = list(names)
            rng.shuffle(order)
            for position, name in enumerate(order, 1):
                first = rng.randrange(2)
                for i in range(2):
                    yield name, {
                        "phase": phase, "pair": 2 * block + i + 1,
                        "position": position,
                        "order": list(LABELS if i == first else LABELS[::-1]),
                    }


def nearest_rank(ordered, percentile):
    return ordered[math.ceil(len(ordered) * percentile / 100) - 1]


def paired_interval(x, y, seed):
    # Resample whole two-pair blocks. Both members of each pair and both
    # launch orders stay together. The estimand is the ratio of medians.
    rng = Random(seed)
    blocks = len(x) // 2
    samples = []
    for _ in range(DRAWS):
        xx, yy = [], []
        for _ in range(blocks):
            i = 2 * rng.randrange(blocks)
            xx.extend((x[i], x[i + 1]))
            yy.extend((y[i], y[i + 1]))
        samples.append(median(xx) / median(yy))
    samples.sort()
    return [nearest_rank(samples, p) for p in (2.5, 97.5)]


def summarize(pairs, seed, name):
    selected = [p for p in pairs if p["phase"] == "measurement"]
    series = {
        label: [p["samples"][label]["ns"] for p in selected] for label in LABELS
    }
    timings = {
        label: {**run.summarize(values), "p95_ns": nearest_rank(sorted(values), 95)}
        for label, values in series.items()
    }
    x, y = (series[k] for k in LABELS)
    ratio = median(x) / median(y)
    interval = paired_interval(x, y, f"commit-bootstrap:{seed}:{name}")
    wins = sum(a > b for a, b in zip(x, y))
    losses = sum(a < b for a, b in zip(x, y))
    by_first = {}
    for first in LABELS:
        indices = [i for i, pair in enumerate(selected) if pair["order"][0] == first]
        by_first[first] = median(x[i] for i in indices) / median(y[i] for i in indices)
    flags = []
    if interval[0] <= 1 <= interval[1]:
        flags.append("CI includes 1")
    if (ratio - 1) * (wins - losses) < 0:
        flags.append("opposite majority")
    if min(by_first.values()) < 1 < max(by_first.values()):
        flags.append("order split")
    if any(t["p95_ns"] > 1.5 * t["median_ns"] for t in timings.values()):
        flags.append("long tail")
    return {
        "timings": timings, "sqlite_over_blood": ratio, "ci95": interval,
        "blood_faster": wins, "ties": len(x) - wins - losses, "blood_slower": losses,
        "ratio_by_first": by_first, "flags": flags,
    }


def image(path):
    require(path.is_file() and not path.is_symlink(), "Missing regular database file")
    require(not any(os.path.lexists(str(path) + tail) for tail in ("-journal", "-wal", "-shm")),
            "Unexpected SQLite sidecar")
    with path.open("rb") as stream:
        h = stream.read(100)
    require(len(h) == 100 and h[:16] == b"SQLite format 3\0", "Invalid database header")
    require(h[24:28] == h[92:96], "Invalid change counter")
    return {
        "bytes": path.stat().st_size, "sha256": run.file_hash(path),
        "page_size": 65536 if h[16:18] == b"\0\1" else int.from_bytes(h[16:18], "big"),
        "reserved": h[20], "counter": int.from_bytes(h[24:28], "big"),
    }


def check_image(info, counter, before=None):
    require(has_fields(info, "bytes", "sha256", "page_size", "reserved", "counter"),
            "Invalid image metadata")
    page = info["page_size"]
    require(integer(page, 512) and page <= 65536 and page & (page - 1) == 0
            and integer(info["bytes"], page) and info["bytes"] % page == 0
            and integer(info["reserved"]) and info["reserved"] <= 255
            and matches(SHA256, info["sha256"]), "Invalid file size or digest")
    require(integer(info["counter"]) and info["counter"] == counter,
            "Change counter differs from the intended commit count")
    if before:
        require(page == before["page_size"] and info["reserved"] == before["reserved"],
                "Existing page format changed")
        require(info["sha256"] != before["sha256"], "Unchanged database file")


def audit(reference, path, expected, timeout, context):
    info = image(path)
    result = run.invoke(reference, path.name, jobs.AUDIT_SQL, path.parent, timeout, context)
    ok, sep, state = result.stdout.partition(b"\n")
    require(ok == b"ok" and sep, f"{context}: native SQLite integrity_check failed")
    observed = hashlib.sha256(state).hexdigest()
    require(observed == expected["sha256"], f"{context}: schema or ordered rows differ")
    require(info == image(path), f"{context}: auditing changed the database")
    return info, observed


def fixtures(reference, specs, root, timeout):
    prepared = {}
    for name, spec in specs.items():
        folder = root / name
        folder.mkdir()
        result = run.invoke(reference, DATABASE, spec.setup, folder, timeout, name)
        require(not result.stdout, f"Unexpected fixture output for {name}")
        info, _ = audit(reference, folder / DATABASE, spec.state, timeout, name)
        check_image(info, 1)
        require(info["page_size"] == spec.page_size, "Requested fixture page size unavailable")
        prepared[name] = {**spec.description(), "image": info}
    return prepared


def execute_pair(case, order, engines, prepared, root, timeout):
    before = prepared[case.fixture]["image"] if case.fixture else None
    samples = {}
    with TemporaryDirectory(dir=root) as tmp:
        paths = {}
        for i, label in enumerate(order):
            folder = Path(tmp) / str(i)
            folder.mkdir()
            path = paths[label] = folder / DATABASE
            initial = None
            if before:
                shutil.copyfile(root / case.fixture / DATABASE, path)
                initial = run.file_hash(path)
                require(initial == before["sha256"], "Fixture copy differs")
            else:
                require(not path.exists(), "Creation must start from a missing file")
            result = run.invoke(engines[label], DATABASE, case.script, folder, timeout, case.name)
            require(not result.stdout, f"{case.name}: unexpected output from {label}")
            samples[label] = {"ns": result.elapsed_ns, "input_sha256": initial}

        # Neither full-file audit lies between the timed members of a pair.
        for label in order:
            info, digest = audit(engines[LABELS[0]], paths[label], case.state, timeout,
                                 f"{case.name} / {label}")
            check_image(info, case.actions["commits"] + (before["counter"] if before else 0),
                        before)
            samples[label].update(image=info, integrity="ok", state_sha256=digest)
    return samples


def sources():
    return {name: run.file_hash(Path(__file__).with_name(name)) for name in SOURCES}


def sqlite_defaults(sqlite, root, timeout):
    settings = run.invoke(sqlite, "settings.sqlite",
                          b"PRAGMA journal_mode;\nPRAGMA synchronous;\nPRAGMA fullfsync;\n",
                          root, timeout, "read SQLite defaults").stdout
    defaults = re.fullmatch(rb"delete\n([1-3])\n([01])\n", settings)
    require(defaults, "Expected a synced, standalone DELETE-journal SQLite build")
    return {"journal_mode": "delete", "synchronous": int(defaults[1]), "fullfsync": int(defaults[2])}


def identities(engines, root, timeout):
    sqlite, blood = (engines[key] for key in LABELS)
    meta = [run.engine_identity(e, root, timeout, identify_sqlite=e.sqlite_cli)
            for e in (sqlite, blood)]
    require(meta[0]["executable_sha256"] != meta[1]["executable_sha256"],
            "Expected distinct SQLite and Blood executables")
    version = run.command_output([str(blood.executable), "--version"], timeout)
    match = re.fullmatch(rb"blood-sqlite ([0-9]+(?:\.[0-9]+)+)\s*", version)
    require(match, "Expected a Blood SQLite CLI")
    return {
        "engines": meta, "blood_version": match.group(1).decode(),
        "arguments": {k: e.command(DATABASE, None)[1:] for k, e in engines.items()},
        "sqlite_defaults": sqlite_defaults(sqlite, root, timeout),
    }


def measure(options):
    engines = {
        LABELS[0]: run.Engine(LABELS[0], run.executable(options.reference), True),
        LABELS[1]: run.Engine(LABELS[1], run.executable(options.candidate)),
    }
    config = {
        "seed": options.seed, "measurement_pairs": options.runs,
        "warmup_pairs": options.warmups, "timeout": options.timeout,
        "clock": "perf_counter_ns", "bootstrap_draws": DRAWS,
        "workload_version": jobs.VERSION, "audit": run.describe_sql(jobs.AUDIT_SQL),
    }
    check_config(config)
    release = re.match(r"\d+(?:\.\d+)*", platform.release())
    report = {
        "format": FORMAT, "kind": "commit-smoke" if options.smoke else "disk-commits",
        "started_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": run.source_identity(options.timeout), "scripts": sources(),
        "blood_compiler": run.blood_toolchain(options.blood_compiler, options.timeout)
        if options.blood_compiler else None,
        "environment": {
            "os": platform.system(), "architecture": platform.machine(),
            "logical_cpus": os.cpu_count(), "python_version": platform.python_version(),
            "kernel_release": release[0] if release else None,
        },
        "config": config,
    }
    specs, cases = jobs.plan(options.seed, options.smoke)
    by_name = {case.name: case for case in cases}
    results = {name: [] for name in by_name}
    with TemporaryDirectory(prefix="disk-commits-") as tmp:
        root = Path(tmp)
        reference = engines[LABELS[0]]
        report.update(identities(engines, root, options.timeout))
        prepared = report["fixtures"] = fixtures(reference, specs, root, options.timeout)
        for name, pair in schedule(by_name, options.seed, options.warmups, options.runs):
            if pair["position"] == 1 and pair["pair"] % 2 == 1:
                print(f"{pair['phase']} pairs {pair['pair']}–{pair['pair']+1} across "
                      f"{len(cases)} workloads", file=sys.stderr)
            pair["samples"] = execute_pair(by_name[name], pair["order"], engines, prepared,
                                           root, options.timeout)
            results[name].append(pair)
        for item in report["engines"]:
            require(run.file_hash(engines[item["label"]].executable) == item["executable_sha256"],
                    "An executable changed during the run")
    require(sources() == report["scripts"], "Benchmark source changed during the run")
    report["cases"] = [
        {**case.description(), "pairs": results[case.name],
         "summary": summarize(results[case.name], options.seed, case.name)}
        for case in cases
    ]
    report["payload_sha256"] = run.payload_sha256(report)
    return report


def check_config(config):
    require(has_fields(config, "seed", "measurement_pairs", "warmup_pairs", "timeout",
                       "clock", "bootstrap_draws", "workload_version", "audit"),
            "Invalid commit configuration")
    require(integer(config["seed"]) and config["seed"] < 2**32,
            "Seed must be an unsigned 32-bit integer")
    for field, minimum in (("warmup_pairs", 2), ("measurement_pairs", 20)):
        value = config[field]
        require(integer(value, minimum) and value % 2 == 0,
                f"Use an even {field} count of at least {minimum}")
    require(type(config["timeout"]) in (int, float) and 0 < config["timeout"] < math.inf,
            "Timeout must be finite and positive")
    require(config["clock"] == "perf_counter_ns" and integer(config["bootstrap_draws"])
            and config["bootstrap_draws"] == DRAWS and integer(config["workload_version"])
            and config["workload_version"] == jobs.VERSION
            and config["audit"] == run.describe_sql(jobs.AUDIT_SQL), "Unknown experiment protocol")


def verify_report(report):
    require(has_fields(report, "format", "kind", "started_at_utc", "source", "scripts",
                       "blood_compiler", "environment", "config", "engines", "blood_version",
                       "arguments", "sqlite_defaults", "fixtures", "cases", "payload_sha256"),
            "Unexpected commit report fields")
    require(integer(report["format"]) and report["format"] == FORMAT
            and report["kind"] in ("disk-commits", "commit-smoke"),
            "Unsupported commit report")
    require(report["payload_sha256"] == run.payload_sha256(report), "Report checksum differs")
    check_provenance(report)
    require(has_fields(report["scripts"], *SOURCES) and
            all(matches(SHA256, value) for value in report["scripts"].values()),
            "Invalid benchmark script digests")
    check_engines({"scope": "cli", "engines": report["engines"]}, False)
    sqlite, blood = report["engines"]
    require(sqlite["executable_sha256"] != blood["executable_sha256"]
            and matches(VERSION, report["blood_version"]), "Invalid engine identities")
    require(report["arguments"] == {
        LABELS[0]: ["-batch", "-bail", "-init", os.devnull, DATABASE],
        LABELS[1]: [DATABASE],
    }, "Unexpected CLI arguments")
    defaults = report["sqlite_defaults"]
    require(has_fields(defaults, "journal_mode", "synchronous", "fullfsync")
            and defaults["journal_mode"] == "delete" and integer(defaults["synchronous"], 1)
            and defaults["synchronous"] <= 3 and integer(defaults["fullfsync"])
            and defaults["fullfsync"] <= 1, "Invalid SQLite settings")
    config = report["config"]
    check_config(config)
    seed = config["seed"]
    specs, cases = jobs.plan(seed, report["kind"] == "commit-smoke")
    prepared = report["fixtures"]
    require(has_fields(prepared, *specs), "Fixture set differs")
    for name, spec in specs.items():
        data = prepared[name]
        require(isinstance(data, dict) and data == {**spec.description(), "image": data.get("image")},
                f"Wrong fixture description for {name}")
        check_image(data["image"], 1)
        require(data["image"]["page_size"] == spec.page_size, "Fixture page size differs")
    entries = report["cases"]
    require(isinstance(entries, list) and len(entries) == len(cases), "Workload count differs")
    warmups, runs = config["warmup_pairs"], config["measurement_pairs"]
    expected = {case.name: [] for case in cases}
    for item in entries:
        require(isinstance(item, dict) and isinstance(item.get("pairs"), list)
                and len(item["pairs"]) == warmups + runs, "Pair count differs")
    for name, pair in schedule(expected, seed, warmups, runs):
        expected[name].append(pair)
    for case, item in zip(cases, entries):
        description = case.description()
        require(has_fields(item, *description, "summary", "pairs")
                and all(item[key] == value for key, value in description.items())
                and all(integer(value) for value in item["actions"].values()),
                f"{case.name}: SQL, actions or expected state differ")
        before = prepared[case.fixture]["image"] if case.fixture else None
        counter = case.actions["commits"] + (before["counter"] if before else 0)
        for recorded, planned in zip(item["pairs"], expected[case.name]):
            require(has_fields(recorded, *planned, "samples")
                    and integer(recorded["pair"], 1) and integer(recorded["position"], 1)
                    and all(recorded[k] == v for k, v in planned.items()),
                    f"{case.name}: pair order or phase differs")
            require(has_fields(recorded["samples"], *LABELS), "Missing paired timing")
            for sample in recorded["samples"].values():
                require(has_fields(sample, "ns", "input_sha256", "image", "integrity", "state_sha256")
                        and integer(sample["ns"], 1), "Invalid sample")
                require(sample["input_sha256"] == (before["sha256"] if before else None),
                        "Starting image differs")
                require(sample["integrity"] == "ok"
                        and sample["state_sha256"] == case.state["sha256"],
                        f"{case.name}: integrity or state differs")
                check_image(sample["image"], counter, before)
        require(item["summary"] == summarize(item["pairs"], seed, case.name),
                f"{case.name}: timing statistics differ")
    return specs, cases


def replay(report, plan, reference):
    specs, cases = plan
    timeout = report["config"]["timeout"]
    sqlite = run.Engine(LABELS[0], run.executable(reference), True)
    with TemporaryDirectory(prefix="verify-commits-") as tmp:
        root = Path(tmp)
        require(run.engine_identity(sqlite, root, timeout, identify_sqlite=True)
                == report["engines"][0], "Live verification needs the recorded SQLite build")
        require(sqlite_defaults(sqlite, root, timeout) == report["sqlite_defaults"],
                "Live SQLite defaults differ")
        prepared = fixtures(sqlite, specs, root, timeout)
        require(prepared == report["fixtures"], "Rebuilt fixtures differ")
        for case, item in zip(cases, report["cases"]):
            observed = execute_pair(case, [sqlite.label], {sqlite.label: sqlite},
                                    prepared, root, timeout)[sqlite.label]
            require(all(p["samples"][sqlite.label]["image"] == observed["image"]
                        for p in item["pairs"]), f"{case.name}: SQLite output image differs")


def markdown(report):
    smoke = report["kind"] == "commit-smoke"
    sqlite, blood = report["engines"]
    config, env = report["config"], report["environment"]
    defaults = report["sqlite_defaults"]
    source = report["source"]
    revision = "Git revision unavailable."
    if source["git_revision"]:
        status = "modified" if source["working_tree_dirty"] else "clean"
        revision = f"Git revision `{source['git_revision'][:12]}` with a {status} working tree."
    cases = report["cases"]
    faster = sum(c["summary"]["sqlite_over_blood"] > 1 for c in cases)
    blood_clear = sum(c["summary"]["ci95"][0] > 1 for c in cases)
    sqlite_clear = sum(c["summary"]["ci95"][1] < 1 for c in cases)
    overlap = len(cases) - blood_clear - sqlite_clear
    lines = [
        "# Disk commits with CLI defaults" + (" (smoke test)" if smoke else ""), "",
        f"SQLite {sqlite['version']} (`{sqlite['executable_sha256'][:12]}`) and "
        f"Blood SQLite {report['blood_version']} (`{blood['executable_sha256'][:12]}`) on "
        f"{env['os']} {env['architecture']}. Seed {config['seed']}. "
        f"Each case ran {config['measurement_pairs']} measured pairs after "
        f"{config['warmup_pairs']} warm-up pairs. Each adjacent block used both launch orders.",
        revision, "",
        f"**Blood had the lower median in {faster} of {len(cases)} workloads.** "
        f"The per-workload intervals favored Blood in {blood_clear} and SQLite in {sqlite_clear}. "
        f"Another {overlap} included parity. These intervals have no correction for multiple comparisons.", "",
        "Times are milliseconds per complete CLI invocation. Every sample used a missing "
        "file or a fresh, checksum-verified copy of a SQLite fixture. The OS cache was left "
        "in place. Native SQLite verified integrity, schema and every row after each run. "
        "The file change counter had to advance once per intended commit.",
        "",
        f"SQLite reported DELETE journaling, synchronous={defaults['synchronous']} and "
        f"fullfsync={defaults['fullfsync']}. Both CLIs used their default commit behavior. "
        "These timings do not establish equivalent crash recovery.", "",
        "Ratios above 1 favor Blood. The 95% intervals use "
        f"{config['bootstrap_draws']:,} paired block resamples for each "
        "ratio of medians. W/T/L counts pairs in which Blood was faster, tied or slower. "
        "An opposite majority means the paired wins and median ratio favor different engines. "
        "An order split means the leading median changes with the starting engine. "
        "A long tail means at least one p95 exceeds 1.5 times its median.", "",
        "| Workload | Starting rows | Rows changed | Page bytes | Commits | SQLite median | SQLite p95 | "
        "Blood median | Blood p95 | SQLite / Blood [95% CI] | W/T/L | Flags |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for item in report["cases"]:
        fixture = report["fixtures"].get(item["fixture"])
        size = f"{fixture['rows']:,}" if fixture else "new"
        page = f"{fixture['page_size']:,}" if fixture else "default"
        summary = item["summary"]
        changed = sum(item["actions"][k] for k in ("inserted", "updated", "deleted"))
        cells = [item["name"], size, f"{changed:,}", page, str(item["actions"]["commits"])]
        for label in LABELS:
            t = summary["timings"][label]
            cells.extend(f"{t[key]/1e6:.3f}" for key in ("median_ns", "p95_ns"))
        low, high = summary["ci95"]
        cells.append(f"{summary['sqlite_over_blood']:.3f}× [{low:.3f}, {high:.3f}]")
        cells.append(f"{summary['blood_faster']}/{summary['ties']}/{summary['blood_slower']}")
        cells.append(", ".join(summary["flags"]) or "—")
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--json", type=Path, help="write a new JSON report")
    action.add_argument("--verify", type=Path, help="check a report and regenerate its table")
    parser.add_argument("--live", action="store_true", help="also replay with the same SQLite build")
    parser.add_argument("--sha256", help="trusted complete-file digest for --verify")
    parser.add_argument("--reference", default="build/sqlite-3.55.0/sqlite3")
    parser.add_argument("--candidate", default="build/blood-sqlite")
    parser.add_argument("--blood-compiler")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--runs", type=int, default=40)
    parser.add_argument("--warmups", type=int, default=4)
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument("--smoke", action="store_true", help="four small validation cases")
    options = parser.parse_args(argv)
    if (options.live or options.sha256) and not options.verify:
        parser.error("--live and --sha256 require --verify")
    if options.json and options.json.exists():
        parser.error("Choose a new output file")
    try:
        if options.verify:
            report = read_report(options.verify, options.sha256)
            plan = verify_report(report)
            if options.live:
                replay(report, plan, options.reference)
        else:
            report = measure(options)
            verify_report(report)
            with options.json.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2, allow_nan=False)
                stream.write("\n")
        print(markdown(report), end="")
    except (BenchmarkError, OSError, TypeError, ValueError, KeyError) as exc:
        print(f"Commit benchmark failed — {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
