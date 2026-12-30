"""Time synced file replacement without starting a database engine on macOS."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

import run


POLICIES = ("fsync", "F_FULLFSYNC")
PHASES = ("write", "file_sync", "rename", "directory_sync", "total")


def replace(root, payload, sync):
    stage, target = root / "stage", root / "target"
    start = perf_counter_ns()
    with stage.open("xb", buffering=0) as stream:
        if stream.write(payload) != len(payload):
            raise run.BenchmarkError("Short write to staged file")
        written = perf_counter_ns()
        sync(stream.fileno())
        flushed = perf_counter_ns()
    os.replace(stage, target)
    renamed = perf_counter_ns()
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        sync(directory)
    finally:
        os.close(directory)
    end = perf_counter_ns()
    if target.read_bytes() != payload:
        raise run.BenchmarkError("Replacement contents differ")
    return {
        "write": written - start, "file_sync": flushed - written,
        "rename": renamed - flushed, "directory_sync": end - renamed,
        "total": end - start,
    }


def measure():
    if platform.system() != "Darwin":
        raise run.BenchmarkError("This experiment requires macOS F_FULLFSYNC")
    import fcntl

    sync = {"fsync": os.fsync, "F_FULLFSYNC": lambda fd: fcntl.fcntl(fd, fcntl.F_FULLFSYNC)}
    report = {
        "kind": "macos-file-replacement",
        "started_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": run.source_identity(10),
        "macos": platform.mac_ver()[0], "architecture": platform.machine(),
        "python": platform.python_version(), "warmups": 4, "runs": 24, "cases": [],
    }
    with TemporaryDirectory(prefix="blood-sqlite-replace-") as tmp:
        root = Path(tmp)
        for size in (4096, 4 * 1024 * 1024):
            (root / "target").write_bytes(os.urandom(size))
            pairs = []
            for i in range(report["warmups"] + report["runs"]):
                payload = os.urandom(size)
                order = POLICIES if i % 2 == 0 else POLICIES[::-1]
                samples = {policy: replace(root, payload, sync[policy]) for policy in order}
                pairs.append({"order": list(order), "ns": samples})
            report["cases"].append({"bytes": size, "pairs": pairs})
    report["payload_sha256"] = run.payload_sha256(report)
    return report


def markdown(report):
    lines = [
        "# Cost of replacing a file on macOS", "",
        f"macOS {report['macos']} on {report['architecture']}, Python {report['python']}. "
        f"Each size used {report['runs']} measured pairs after {report['warmups']} warm-up pairs. "
        "The policy that runs first alternates. Both write the same "
        "fresh random bytes in each pair. Data generation and full readback checks run outside the timer.",
        "",
        "This control measures the filesystem operations behind a "
        "synced replacement without starting either SQL engine. The same flush request applies to the file and directory. "
        "An unsupported request stops the experiment. These times include Python overhead "
        "and cannot be subtracted directly from an engine benchmark.", "",
        "Values are median milliseconds ± median absolute deviation. Write includes opening "
        "the staged file. Rename includes closing it. Directory sync includes opening and "
        "closing the directory. Each total is timed directly, so column medians may not add up.", "",
        "| KiB | Request | Write | File sync | Rename | Directory sync | Total |",
        "| ---: | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for case in report["cases"]:
        pairs = case["pairs"][report["warmups"]:]
        for policy in POLICIES:
            cells = [str(case["bytes"] // 1024), f"`{policy}`"]
            for phase in PHASES:
                timing = run.summarize([p["ns"][policy][phase] for p in pairs])
                cells.append(f"{timing['median_ns']/1e6:.3f} ± {timing['mad_ns']/1e6:.3f}")
            lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()
    if args.json.exists():
        parser.error("Choose a new JSON file")
    try:
        report = measure()
        with args.json.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print(markdown(report), end="")
    except (OSError, run.BenchmarkError) as error:
        sys.exit(f"File replacement benchmark failed — {error}")


if __name__ == "__main__":
    main()
