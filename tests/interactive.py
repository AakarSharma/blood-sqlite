"""Exercise the shell as a byte stream and through a genuine terminal."""

from contextlib import closing
import os
from pathlib import Path
import select
import sqlite3
import subprocess
import tempfile
import unittest

from cli import BINARY, run_cli


class ShellTests(unittest.TestCase):
    def test_multiline_sql_escaped_separators_and_commands(self):
        script = """-- This semicolon is in a comment ;
/* this one ;
   is too */
.headers on
.separator ~
.nullvalue missing
CREATE TABLE "q;r" (id INTEGER PRIMARY KEY, text TEXT);
INSERT INTO [q;r] VALUES (1,'tea;
it''s warm'),(2,NULL); /*done*/
CREATE VIEW v AS SELECT * FROM [q;r];
CREATE INDEX q_by_text ON [q;r](text);
.tables
.indexes q;r
.schema v
SELECT id,text AS `name;` FROM v
ORDER BY id;
.headers off
SELECT 42; SELECT 'a; b'; -- done
.quit
SELECT 0;
"""
        result = run_cli("--interactive", script=script.encode())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(
            result.stdout.decode(),
            "q;r\nv\nq_by_text\nCREATE VIEW v AS SELECT * FROM [q;r];\nid~name;\n"
            "1~tea;\nit's warm\n2~missing\n42\na; b\n",
        )

    def test_open_transaction_and_sql_errors_do_not_end_the_session(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "saved.sqlite"
            script = b"""CREATE TABLE t(id INTEGER PRIMARY KEY);
BEGIN;
INSERT INTO t VALUES (1);
INSERT INTO t VALUES (1);
SELECT count(*) FROM t;
INSERT INTO t VALUES (2);
COMMIT;
BEGIN;
DELETE FROM t;
SELECT count(*) FROM t;
.exit
"""
            result = run_cli("--interactive", path, script=script)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn(b"UNIQUE", result.stderr)
            self.assertEqual(result.stdout, b"1\n0\n")
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                self.assertEqual(db.execute("SELECT id FROM t ORDER BY id").fetchall(), [(1,), (2,)])
            before = path.read_bytes()
            result = run_cli("--readonly", "--interactive", path, script=b"DELETE FROM t;\nSELECT sum(id) FROM t;\n")
            self.assertEqual(result.returncode, 1)
            self.assertIn(b"readonly", result.stderr)
            self.assertEqual(result.stdout, b"3\n")
            self.assertEqual(path.read_bytes(), before)

    def test_eof_utf8_and_error_recovery(self):
        value = ("🍒" * 6000 + ";鴨").encode()
        result = run_cli("--interactive", script=b"bad sql;\n.headers wrong\nSELECT '" + value + b"'")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, value + b"\n")
        self.assertEqual(result.stderr.count(b"Error: "), 2)
        self.assertNotEqual(run_cli("--interactive", script=b"SELECT 'open").returncode, 0)
        self.assertNotEqual(run_cli("--interactive", ":memory:", "SELECT 1;").returncode, 0)

    @unittest.skipUnless(os.name == "posix", "requires a pseudo-terminal")
    def test_tty_starts_shell_and_streams_before_eof(self):
        master, slave = os.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        with subprocess.Popen(
            [BINARY], stdin=slave, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        ) as proc:
            try:
                self.assertTrue(select.select([proc.stderr], [], [], 10)[0])
                self.assertIn(b"Blood SQLite", proc.stderr.readline())
                os.write(master, b"SELECT 2 +\n 40;\n")
                self.assertTrue(select.select([proc.stdout], [], [], 10)[0])
                self.assertEqual(proc.stdout.readline(), b"42\n")
                os.write(master, b".exit\n")
                self.assertEqual(proc.wait(timeout=10), 0)
                prompts = proc.stderr.read()
                self.assertIn(b"blood> ", prompts)
                self.assertIn(b"   ... ", prompts)
            finally:
                if proc.poll() is None:
                    proc.kill()


if __name__ == "__main__":
    unittest.main()
