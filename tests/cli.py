"""End-to-end checks for public examples and shell behavior."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
BINARY = os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite"))
SALES = (ROOT / "examples" / "sales.sql").read_bytes()


def run_cli(*args, script=b""):
    return subprocess.run(
        [BINARY, *args], input=script, capture_output=True, timeout=15, check=False
    )


class CommandLine(unittest.TestCase):
    def test_batch_boundaries_preserve_utf8_and_exact_eof(self):
        text = "🍵".encode()
        for size in (256 * 1024, 4 * 1024 * 1024, 8 * 1024 * 1024):
            with self.subTest(size=size):
                result = run_cli(script=b"SELECT 9;".ljust(size))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, b"9\n")
                script = b"SELECT '".rjust(size - 1) + text + b"';"
                result = run_cli(script=script)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, text + b"\n")

    def test_invalid_utf8_in_final_block_prevents_earlier_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.db"
            script = b"CREATE TABLE t(x);".ljust(4 * 1024 * 1024) + b"\xf0\x9f"
            result = run_cli(path, script=script)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertFalse(path.exists())

    def test_readme_example_and_sqlite_roundtrip(self):
        expected = b"name|sold|revenue_cents\nTea|5|1250\nCoffee|2|800\nCocoa|0|0\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sales.db"
            result = run_cli("--header", path, script=SALES)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, expected)
            reference = subprocess.run(
                [
                    "sqlite3",
                    "-batch",
                    "-bail",
                    "-init",
                    os.devnull,
                    "-header",
                    ":memory:",
                ],
                input=SALES,
                capture_output=True,
                timeout=15,
                check=True,
            )
            self.assertEqual(result.stdout, reference.stdout)
            checked = subprocess.run(
                [
                    "sqlite3",
                    "-batch",
                    "-bail",
                    "-init",
                    os.devnull,
                    path,
                    "PRAGMA integrity_check; SELECT sum(units) FROM sales;",
                ],
                capture_output=True,
                timeout=15,
                check=True,
            )
            self.assertEqual(checked.stdout, b"ok\n7\n")

    def test_text_output(self):
        result = run_cli(
            "--header",
            "--separator",
            ",",
            "--nullvalue",
            "NULL",
            ":memory:",
            "SELECT 1 AS id, '太陽' AS name, NULL AS n;",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.decode(), "id,name,n\n1,太陽,NULL\n")
        self.assertEqual(run_cli(script=b"SELECT X'01FF', 2;").stdout, b"\x01\xff|2\n")

    def test_invalid_inputs_fail_without_a_trap(self):
        for args, script in [
            (["--separator"], b""),
            (["--sync"], b""),
            (["--sync", "off"], b""),
            (["--unknown"], b""),
            ([], b"SELECT \xff;"),
            ([], b"SELECT unknown;"),
            ([], b"BEGIN; BEGIN;"),
            (["--readonly"], b"CREATE TABLE t(a);"),
        ]:
            with self.subTest(args=args, script=script):
                result = run_cli(*args, script=script)
                self.assertEqual(result.returncode, 1)
                self.assertIn(b"Error:", result.stderr)
                self.assertFalse(result.stdout)

    @unittest.skipUnless(os.name == "posix", "POSIX permission checks")
    def test_sync_modes_preserve_permissions_and_statement_boundaries(self):
        for mode in (None, "full", "fsync"):
            flags = ["--sync", mode] if mode else []
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "café events.db"
                created = run_cli(*flags, path, "CREATE TABLE t(id INTEGER PRIMARY KEY);")
                self.assertEqual(created.returncode, 0, created.stderr)
                self.assertEqual(path.stat().st_mode & 0o077, 0)
                path.chmod(0o640)
                edited = run_cli(
                    *flags, path,
                    "INSERT INTO t VALUES (1); BEGIN; INSERT INTO t VALUES (2); ROLLBACK;"
                    "INSERT INTO t VALUES (3); INSERT INTO t VALUES (3);",
                )
                self.assertEqual(edited.returncode, 1)
                self.assertNotIn(b"blood trap", edited.stderr)
                self.assertEqual(path.stat().st_mode & 0o777, 0o640)
                self.assertFalse(list(path.parent.glob("*.blood-tmp-*")))
                checked = subprocess.run(
                    ["sqlite3", "-batch", "-bail", "-init", os.devnull, path,
                     "PRAGMA integrity_check; SELECT id FROM t ORDER BY id;"],
                    capture_output=True, timeout=15, check=True,
                )
                self.assertEqual(checked.stdout, b"ok\n1\n3\n")

    def test_fsync_mode_respects_sidecar_and_readonly_refusals(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "guard.db"
            created = run_cli("--sync", "fsync", path, "CREATE TABLE t(id);")
            self.assertEqual(created.returncode, 0, created.stderr)
            before = path.read_bytes()
            attempt = run_cli("--sync", "fsync", "--readonly", path, "INSERT INTO t VALUES(1)")
            self.assertEqual(attempt.returncode, 1)
            path.with_suffix(".db-journal").touch()
            attempt = run_cli("--sync", "fsync", path, "INSERT INTO t VALUES(2)")
            self.assertEqual(attempt.returncode, 1)
            self.assertIn(b"sidecar", attempt.stderr)
            self.assertEqual(path.read_bytes(), before)

    def test_earlier_results_survive_later_error(self):
        result = run_cli(script=b"SELECT 'ok;'; SELECT * FROM missing;")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"ok;\n")
        self.assertIn(b"missing", result.stderr)


if __name__ == "__main__":
    unittest.main()
