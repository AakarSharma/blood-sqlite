"""Compile a checksum-pinned native SQLite reference and timer for comparisons."""

from hashlib import sha3_256
import os
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
VERSION = "3.55.0"
RELEASE = "sqlite-amalgamation-3550000"
DOWNLOAD = f"https://www.sqlite.org/2026/{RELEASE}.zip"
SHA3 = "d1ae05ff834bde94ce8d795034d3727ea12fae09711b96703539ba580b824214"
DESTINATION = ROOT / "build" / f"sqlite-{VERSION}"


def build():
    compiler = os.environ.get("CC", "cc")
    DESTINATION.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=DESTINATION) as directory:
        work = Path(directory)
        archive = work / "source.zip"
        run(
            [
                "curl", "--proto", "=https", "--proto-redir", "=https",
                "--retry", "3", "-fsSL", DOWNLOAD, "-o", str(archive),
            ],
            check=True,
        )
        if sha3_256(archive.read_bytes()).hexdigest() != SHA3:
            raise SystemExit(f"SHA3-256 mismatch for {DOWNLOAD}")
        with ZipFile(archive) as source:
            for filename in ("sqlite3.c", "sqlite3.h", "sqlite3ext.h", "shell.c"):
                (work / filename).write_bytes(source.read(f"{RELEASE}/{filename}"))

        flags = ["-O3", "-DNDEBUG"]
        libraries = ["-lm"]
        if sys.platform.startswith("linux"):
            libraries.extend(("-ldl", "-pthread"))
        run([compiler, *flags, "-c", "sqlite3.c", "-o", "sqlite3.o"], cwd=work, check=True)
        run(
            [compiler, *flags, "shell.c", "sqlite3.o", *libraries, "-o", "sqlite3"],
            cwd=work,
            check=True,
        )
        run(
            [
                compiler, "-std=c11", "-O2", "-Wall", "-Wextra", "-I.",
                str(ROOT / "bench" / "sqlite_timer.c"), "sqlite3.o", *libraries,
                "-o", "sqlite_timer",
            ],
            cwd=work,
            check=True,
        )
        for name in ("sqlite3", "sqlite_timer"):
            (work / name).replace(DESTINATION / name)
    run([str(DESTINATION / "sqlite3"), "--version"], check=True)


if __name__ == "__main__":
    build()
