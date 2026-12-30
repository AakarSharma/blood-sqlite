"""Offline file and CLI checks for immediate foreign keys, using SQLite as the reference."""

from contextlib import closing
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite"))


class ForeignKeys(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "keys.db"

    def blood(self, sql, *, error=None):
        before = self.path.read_bytes() if error and self.path.exists() else None
        result = subprocess.run(
            [CLI, str(self.path)], input=sql, capture_output=True, text=True, timeout=15, check=False,
        )
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertGreater(result.returncode, 0, result.stderr)
            self.assertIn(error, result.stderr)
            self.assertNotIn("blood trap", result.stderr)
            if before is not None:
                self.assertEqual(self.path.read_bytes(), before)
        return result.stdout

    def compare_pragma(self, pragma):
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute(pragma).fetchall()
        expected = "".join("|".join("" if v is None else str(v) for v in row) + "\n" for row in rows)
        self.assertEqual(self.blood(pragma), expected)

    def test_sqlite_child_definitions_and_dirty_rows(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                PRAGMA foreign_keys=OFF;
                CREATE TABLE p(id INTEGER PRIMARY KEY, a TEXT, b INTEGER, UNIQUE(a,b));
                CREATE TABLE c(id INTEGER PRIMARY KEY, ref REFERENCES p, n, label, note TEXT,
                    CONSTRAINT pair FOREIGN KEY(n,label) REFERENCES p(b,a)
                    ON DELETE NO ACTION ON UPDATE NO ACTION NOT DEFERRABLE INITIALLY IMMEDIATE);
                INSERT INTO p VALUES(1,'42',7);
                INSERT INTO c VALUES(-7,2,8,'42','old'),(1,'001','007',42,'ok'),(2,NULL,NULL,'x','null');
            """)
        self.compare_pragma("PRAGMA foreign_key_list(c);")
        self.compare_pragma("PRAGMA foreign_key_check(c);")
        self.compare_pragma("PRAGMA foreign_key_check;")
        self.blood("PRAGMA foreign_keys=ON; UPDATE c SET note='kept' WHERE id=-7;")
        for sql in (
            "UPDATE c SET ref=3 WHERE id=-7;",
            "DELETE FROM p;",
            "UPDATE p SET b=9;",
            "DROP TABLE p;",
            "INSERT OR IGNORE INTO c VALUES(3,1,7,42,'ok'),(4,99,7,42,'bad');",
            "INSERT OR REPLACE INTO p VALUES(1,'other',8);",
        ):
            with self.subTest(sql=sql):
                self.blood("PRAGMA foreign_keys=ON; " + sql, error="FOREIGN KEY constraint failed")
        self.blood("PRAGMA foreign_keys=ON; INSERT INTO p VALUES(2,'42',8);")
        self.compare_pragma("PRAGMA foreign_key_check;")
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(db.execute("SELECT note FROM c WHERE id=-7").fetchone(), ("kept",))

    def test_blood_schema_is_enforceable_by_sqlite(self):
        self.assertEqual(self.blood("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE parent(k TEXT, n INT, PRIMARY KEY(n,k));
            CREATE TABLE child(x, y, FOREIGN KEY(x,y) REFERENCES parent);
            BEGIN;
            PRAGMA foreign_keys=OFF;
            PRAGMA foreign_keys;
            INSERT INTO parent VALUES('42',7);
            INSERT INTO child VALUES('007',42),(NULL,'absent');
            COMMIT;
        """), "1\n")
        self.assertEqual(self.blood("PRAGMA foreign_keys;"), "0\n")
        self.compare_pragma("PRAGMA foreign_key_list(child);")
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("PRAGMA foreign_keys=ON")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            db.execute("INSERT INTO child VALUES(7,'42')")
            db.commit()
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM parent")
        self.blood("PRAGMA foreign_keys=ON; DELETE FROM parent;", error="FOREIGN KEY constraint failed")
        self.blood("PRAGMA foreign_keys=ON; DROP TABLE child; DROP TABLE parent;")

    def test_wrong_target_and_unavailable_parent(self):
        self.blood("""
            CREATE TABLE missing(x REFERENCES absent);
            CREATE TABLE p(v TEXT);
            CREATE INDEX nonunique ON p(v);
            CREATE TABLE wrong(v REFERENCES p(v));
            INSERT INTO missing VALUES(1),(NULL);
        """)
        self.compare_pragma("PRAGMA foreign_key_check(missing);")
        self.blood("PRAGMA foreign_key_check(wrong);", error="foreign key mismatch")
        self.blood("PRAGMA foreign_keys=ON; INSERT INTO wrong VALUES('x');", error="foreign key mismatch")
        self.blood("PRAGMA foreign_keys=ON; INSERT INTO missing VALUES(2);", error="no such table")
        self.blood("CREATE UNIQUE INDEX parent_key ON p(v);")
        self.blood("PRAGMA foreign_keys=ON; INSERT INTO wrong VALUES('x');", error="FOREIGN KEY constraint failed")

    def test_files_with_unsupported_actions_are_never_rewritten(self):
        for i, clause in enumerate(("ON DELETE CASCADE", "ON UPDATE SET NULL", "DEFERRABLE INITIALLY DEFERRED")):
            with self.subTest(clause=clause):
                self.path = self.path.with_name(f"action-{i}.db")
                with closing(sqlite3.connect(self.path)) as db:
                    db.executescript(f"CREATE TABLE p(k INTEGER PRIMARY KEY); CREATE TABLE c(x REFERENCES p {clause});")
                self.blood("INSERT INTO p VALUES(1);", error="Error:")


if __name__ == "__main__":
    unittest.main()
