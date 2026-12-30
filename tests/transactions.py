"""Check transaction rollback and file persistence against native SQLite."""

import os
from pathlib import Path
from random import Random
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
BLOOD = os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite"))
SQLITE = shutil.which("sqlite3")
SNAPSHOT_SQL = """
PRAGMA integrity_check;
PRAGMA schema_version;
PRAGMA user_version;
SELECT type, name, tbl_name FROM sqlite_schema ORDER BY type, name;
SELECT id, tag, serial, grp, note FROM events ORDER BY id;
SELECT name, seq FROM sqlite_sequence ORDER BY name;
"""


def run_sql(command, database, script):
    return subprocess.run(
        [*command, str(database)],
        input=script.encode("utf-8"),
        capture_output=True,
        timeout=15,
        check=False,
    )


@unittest.skipUnless(SQLITE, "requires the SQLite CLI")
class Transactions(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.reference = [SQLITE, "-batch", "-bail", "-init", os.devnull]
        self.candidate = [BLOOD]

    def fixture(self, seed):
        rng = Random(seed)
        ids = list(range(1, 41))
        rng.shuffle(ids)
        values = ",".join(
            f"({key},'tag-{key}','serial-{key}',{rng.randrange(4)},'note-{key}')"
            for key in ids
        )
        script = f"""
        CREATE TABLE neighbors(k INTEGER PRIMARY KEY);
        INSERT INTO neighbors VALUES (11), (12);
        CREATE TABLE events(id INTEGER PRIMARY KEY AUTOINCREMENT, tag TEXT UNIQUE,
                            serial TEXT UNIQUE, grp INTEGER, note TEXT NOT NULL DEFAULT 'default');
        CREATE INDEX event_group ON events(grp, id);
        BEGIN;
        INSERT INTO events VALUES {values};
        PRAGMA user_version = 5;
        COMMIT;
        """
        original = self.root / f"fixture-{seed}.db"
        result = run_sql(self.reference, original, script)
        self.assertEqual(result.returncode, 0, result.stderr)
        databases = (self.root / f"reference-{seed}.db", self.root / f"blood-{seed}.db")
        for database in databases:
            shutil.copyfile(original, database)
        return databases

    def execute_pair(self, databases, script, error=None):
        reference = run_sql(self.reference, databases[0], script)
        candidate = run_sql(self.candidate, databases[1], script)
        with self.subTest(implementation="sqlite"):
            if error is None:
                self.assertEqual(reference.returncode, 0, reference.stderr)
            else:
                self.assertGreater(reference.returncode, 0, reference.stderr)
                self.assertIn(error, reference.stderr.lower())
        with self.subTest(implementation="blood"):
            if error is None:
                self.assertEqual(candidate.returncode, 0, candidate.stderr)
            else:
                self.assertGreater(candidate.returncode, 0, candidate.stderr)
                self.assertIn(error, candidate.stderr.lower())
            self.assertNotIn(b"blood trap", candidate.stderr.lower())
        self.assertEqual(reference.stdout, candidate.stdout)
        return reference.stdout

    def assert_same_database(self, databases):
        reference, candidate = (
            run_sql(self.reference, database, SNAPSHOT_SQL) for database in databases
        )
        self.assertEqual(reference.returncode, 0, reference.stderr)
        self.assertEqual(candidate.returncode, 0, candidate.stderr)
        self.assertTrue(reference.stdout.startswith(b"ok\n"), reference.stdout)
        self.assertTrue(candidate.stdout.startswith(b"ok\n"), candidate.stdout)
        self.assertEqual(reference.stdout, candidate.stdout)

    def test_begin_is_not_an_unnamed_savepoint(self):
        for seed, command in enumerate(("RELEASE ''", "ROLLBACK TO ''")):
            with self.subTest(command=command):
                databases = self.fixture(seed)
                original = databases[1].read_bytes()
                self.execute_pair(
                    databases,
                    f"BEGIN; UPDATE events SET note = 'uncommitted' WHERE id = 1;\n{command};\nCOMMIT;",
                    error=b"no such savepoint",
                )
                self.assertTrue(
                    databases[1].read_bytes() == original,
                    "invalid savepoint operation changed the committed file",
                )
                self.assert_same_database(databases)

    def test_explicit_empty_savepoint_can_be_rolled_back_and_released(self):
        databases = self.fixture(2)
        result = self.execute_pair(
            databases,
            """
            BEGIN;
            UPDATE events SET note = 'committed' WHERE id = 1;
            SAVEPOINT '';
            UPDATE events SET note = 'discarded' WHERE id = 1;
            ROLLBACK TO '';
            RELEASE '';
            COMMIT;
            SELECT note FROM events WHERE id = 1;
            """,
        )
        self.assertEqual(result, b"committed\n")
        self.assert_same_database(databases)

    def test_mixed_undo_restores_rows_indexes_and_autoids_across_savepoints(self):
        for seed in range(10, 18):
            with self.subTest(seed=seed):
                databases = self.fixture(seed)
                rng = Random(seed)
                group = rng.randrange(4)
                threshold = rng.randint(18, 32)
                delete = (
                    "DELETE FROM events"
                    if seed % 2 == 0
                    else f"DELETE FROM events WHERE id <= {threshold}"
                )
                finish = (
                    "RELEASE stage; ROLLBACK"
                    if seed % 3 == 0
                    else "ROLLBACK TO stage; RELEASE stage; COMMIT"
                )
                result = self.execute_pair(
                    databases,
                    f"""
                    BEGIN;
                    UPDATE events SET id = 901, grp = {group} WHERE id = 1;
                    SAVEPOINT stage;
                    INSERT OR REPLACE INTO events VALUES (2, 'tag-3', 'serial-4', {group}, 'replaced');
                    UPDATE events SET note = 'edited' WHERE id = 5;
                    DROP INDEX event_group;
                    CREATE INDEX temporary_index ON events(note, grp);
                    DROP TABLE neighbors;
                    PRAGMA user_version = 19;
                    {delete};
                    INSERT INTO events(tag, serial, grp) VALUES ('discard-me', 'discard-seq', {group});
                    SAVEPOINT nested;
                    DROP TABLE events;
                    CREATE TABLE events(value TEXT);
                    INSERT INTO events VALUES ('different schema');
                    ROLLBACK TO nested;
                    RELEASE nested;
                    PRAGMA schema_version;
                    SELECT grp, COUNT(*) FROM events GROUP BY grp ORDER BY grp;
                    {finish};
                    INSERT INTO events(tag, serial, grp) VALUES ('after', 'after-seq', {group});
                    SELECT id, tag FROM events WHERE grp = {group} ORDER BY id;
                    SELECT id FROM events WHERE tag = 'after';
                    SELECT k FROM neighbors ORDER BY k;
                    """,
                )
                next_id = 41 if seed % 3 == 0 else 902
                self.assertTrue(
                    result.endswith(f"{next_id}\n11\n12\n".encode("ascii")), result
                )
                self.assert_same_database(databases)

    def test_failed_writes_leave_the_previous_commit_unchanged(self):
        failures = (
            (
                "UPDATE events SET id = CASE id WHEN 5 THEN 605 ELSE 7 END WHERE id IN (5, 6)",
                b"unique",
            ),
            (
                "INSERT OR REPLACE INTO events VALUES (2,'tag-3','serial-4',1,'replace'),('bad','new','new',1,'reject')",
                b"datatype mismatch",
            ),
            ("CREATE UNIQUE INDEX invalid_group ON events(grp)", b"unique"),
            ("ROLLBACK TO missing_frame", b"no such savepoint"),
        )
        for index, (failure, error) in enumerate(failures):
            seed = 100 + index
            with self.subTest(seed=seed):
                databases = self.fixture(seed)
                group = Random(seed).randrange(4)
                self.execute_pair(
                    databases,
                    f"INSERT INTO events(tag, serial, grp) VALUES ('durable', 'durable-seq', {group});",
                )
                original = databases[1].read_bytes()
                self.execute_pair(
                    databases,
                    f"""
                    SAVEPOINT outer_frame;
                    UPDATE events SET id = 99 WHERE id = 1;
                    SAVEPOINT inner_frame;
                    DROP INDEX event_group;
                    CREATE INDEX temporary_index ON events(note);
                    DELETE FROM events WHERE id > 20;
                    INSERT INTO events(tag, serial, grp) VALUES ('private', 'private-seq', {group});
                    RELEASE inner_frame;
                    SELECT COUNT(*), MAX(id) FROM events;
                    {failure};
                    RELEASE outer_frame;
                    """,
                    error=error,
                )
                self.assertTrue(
                    databases[1].read_bytes() == original,
                    "failed transaction changed the committed file",
                )
                self.assert_same_database(databases)

    def test_failed_autocommit_leaves_keys_and_returning_rows_unpublished(self):
        failures = (
            (
                "UPDATE events SET id = CASE id WHEN 5 THEN 605 ELSE 7 END WHERE id IN (5, 6);",
                b"unique",
            ),
            (
                "INSERT INTO events(tag, serial, grp) VALUES ('first', 'a', 1), ('second', 'b', 2) "
                "RETURNING abs(CASE tag WHEN 'second' THEN -9223372036854775808 ELSE id END);",
                b"integer overflow",
            ),
        )
        for index, (failure, error) in enumerate(failures):
            with self.subTest(error=error):
                databases = self.fixture(200 + index)
                original = databases[1].read_bytes()
                self.assertEqual(
                    self.execute_pair(databases, failure, error=error), b""
                )
                self.assertTrue(
                    databases[1].read_bytes() == original,
                    "failed statement changed the committed file",
                )
                self.assert_same_database(databases)


if __name__ == "__main__":
    unittest.main()
