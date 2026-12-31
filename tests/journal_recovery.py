"""Abrupt writer exits and recovery by a fresh native SQLite process."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SQLITE = os.environ.get("SQLITE3", "sqlite3")
PAGE_SIZE = 4096
MAGIC = bytes.fromhex("d9d505f920a163d7")
EXITS = {"body": 80, "hot": 81, "partial": 82, "database": 83, "committed": 84}
CREATE = """
PRAGMA page_size=4096;
PRAGMA auto_vacuum=NONE;
PRAGMA journal_mode=DELETE;
BEGIN;
CREATE TABLE jobs(id INTEGER PRIMARY KEY, lane INTEGER, units INTEGER, note TEXT);
WITH RECURSIVE seq(x) AS (VALUES(1) UNION ALL SELECT x+1 FROM seq WHERE x<32768)
INSERT INTO jobs SELECT x,(x*17)%53, (x%9000)+100, printf('entry-%052d',x) FROM seq;
CREATE INDEX lane_ix ON jobs(lane);
COMMIT;
"""
FIRST = f"""
BEGIN;
UPDATE jobs SET lane=17, units=5051, note='first-{'a' * 1100}' WHERE id=1200;
UPDATE jobs SET units=6222, note='first-bbbbbbbbbbbbbbbbbbbbbbbbbbbb' WHERE id=11770;
UPDATE jobs SET units=7333, note='first-cccccccccccccccccccccccccccc' WHERE id=29870;
UPDATE jobs SET lane=1000 WHERE id BETWEEN 20480 AND 20735;
COMMIT;
"""
SECOND = """
BEGIN;
UPDATE jobs SET units=8444, note='other-zzzzzzzzzzzzzzzzzzzzzzzzzzzz' WHERE id=11770;
COMMIT;
"""
AUDIT = "PRAGMA integrity_check; SELECT id,lane,units,note FROM jobs ORDER BY id;"


def build_fault_cli(directory):
    bundled = [ROOT / ".local" / name / "blood" for name in ("bin", "toolchain")]
    compiler = os.environ.get("BLOOD") or next((str(p) for p in bundled if p.is_file()), "blood")
    if Path(compiler).is_file():
        compiler = str(Path(compiler).resolve())
    project = directory / "project"
    project.mkdir()
    for path in [*ROOT.glob("*.blood"), ROOT / "package.lock"]:
        shutil.copyfile(path, project / path.name)
    for subdir in ("engine", "storage", "examples"):
        shutil.copytree(ROOT / subdir, project / subdir)
    shutil.copyfile(ROOT / "tests/journal_crash.blood.fixture", project / "engine/crash.blood")

    # Give the test layer permission to exit. Only instrument the temporary CLI.
    for name in ("main.blood", "engine/file.blood", "engine/bounded_commit.blood"):
        path = project / name
        text = re.sub(
            r"needs \{ ([^{}]*std\.sys\.Random[^{}]*) \}",
            r"needs { std.sys.Process, \1 }", path.read_text(),
        )
        path.write_text(text)
    target = project / "engine/bounded_commit.blood"
    text = target.read_text()
    anchor = "provide { PosixFlush(0) }"
    if text.count(anchor) != 1:
        raise RuntimeError("Expected one journal sync provider")
    target.write_text(text.replace(anchor, "provide { PosixFlush(0), CrashBoundary(path) }"))
    binary = directory / "fault-cli"
    env = os.environ.copy()
    env.pop("BLOOD_DB", None)
    subprocess.run(
        [compiler, "--frozen", "build", "--release", "--opt", "3", "-o", str(binary)],
        cwd=project, check=True, timeout=180, env=env,
    )
    return binary


def sqlite(path, sql):
    return subprocess.run(
        [SQLITE, "-batch", "-bail", "-init", os.devnull, "-list", "-noheader", str(path)],
        input=sql.encode(), capture_output=True, timeout=30, check=True,
    ).stdout


def blood(cli, path, sql):
    return subprocess.run(
        [cli, str(path)],
        input=sql.encode(), capture_output=True, timeout=30,
    )


@unittest.skipUnless(sys.platform in ("darwin", "linux"), "requires the rollback journal writer")
class JournalRecovery(unittest.TestCase):
    def counter(self, raw):
        self.assertEqual(raw[24:28], raw[92:96])
        return int.from_bytes(raw[24:28], "big")

    def test_sqlite_recovers_each_process_exit(self):
        with tempfile.TemporaryDirectory(prefix="blood-journal-") as temp:
            root = Path(temp)
            cli = build_fault_cli(root)
            source = root / "source.db"
            sqlite(source, CREATE)
            original = source.read_bytes()
            self.assertEqual(int.from_bytes(original[16:18], "big"), PAGE_SIZE)
            self.assertGreater(len(original), 1 << 20)
            counter = self.counter(original)
            images, expected = [], []
            for i, sql in enumerate(("", FIRST, FIRST + SECOND)):
                model = root / f"model-{i}.db"
                clean = root / f"control-{i}.db"
                shutil.copyfile(source, model)
                shutil.copyfile(source, clean)
                audit = sqlite(model, sql + AUDIT)
                self.assertTrue(audit.startswith(b"ok\n"))
                self.assertEqual(audit.count(b"\n"), 32769)
                if sql:
                    result = blood(cli, clean, sql)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertFalse(Path(f"{clean}-journal").exists())
                self.assertEqual(sqlite(clean, AUDIT), audit)
                images.append(clean.read_bytes())
                self.assertEqual(self.counter(images[-1]), counter + i)
                expected.append(audit)

            # A split grows the main file. Recovery must truncate it to the
            # pre-transaction length when the new pages have reached disk.
            self.assertGreater(len(images[1]), len(original))
            sizes = {}
            for tx in (1, 2):
                for stage, exit_code in EXITS.items():
                    with self.subTest(tx=tx, stage=stage):
                        path = root / f"{tx}-{stage}.db"
                        shutil.copyfile(source, path)
                        result = blood(cli, path, FIRST + SECOND)
                        self.assertEqual(result.returncode, exit_code, result.stderr)
                        journal = Path(f"{path}-journal")
                        log = journal.read_bytes()
                        raw = path.read_bytes()
                        if stage == "body":
                            self.assertEqual(log[:12], bytes(12))
                        elif stage == "committed":
                            self.assertEqual(log[:28], bytes(28))
                        else:
                            self.assertEqual(log[:8], MAGIC)
                            count = int.from_bytes(log[8:12], "big")
                            self.assertEqual(len(log), PAGE_SIZE + count * (PAGE_SIZE + 8))
                            sizes[tx] = count
                        if stage == "partial":
                            self.assertTrue(raw != images[tx-1] and raw != images[tx])
                        else:
                            complete = tx if stage in ("database", "committed") else tx - 1
                            self.assertTrue(raw == images[complete])

                        # Let SQLite see the untouched journal and perform recovery itself.
                        committed = tx if stage == "committed" else tx - 1
                        self.assertEqual(sqlite(path, AUDIT), expected[committed])
                        recovered = path.read_bytes()
                        self.assertEqual(len(recovered), len(images[committed]))
                        self.assertEqual(self.counter(recovered), counter + committed)
                        if journal.exists():
                            self.assertNotEqual(journal.read_bytes()[:8], MAGIC)
            self.assertGreater(sizes.get(1, 0), 16)
            self.assertIn(2, sizes)
            self.assertLess(sizes[2], sizes[1])


if __name__ == "__main__":
    unittest.main()
