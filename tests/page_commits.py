"""Compare small, successive commits to large native SQLite databases."""

from contextlib import closing
from itertools import zip_longest
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite"))
MIN_ID, MAX_ID = -(2**63), 2**63 - 1


def create_fixture(path, page_size, indexed):
    with closing(sqlite3.connect(path)) as db:
        db.executescript(f"""
            PRAGMA page_size={page_size};
            PRAGMA auto_vacuum=NONE;
            PRAGMA user_version=73;
            CREATE TABLE jobs(id INTEGER PRIMARY KEY, lane INTEGER, units INTEGER, note TEXT);
        """)
        keys = [MIN_ID, *range(-32768, 32768, 2), MAX_ID]
        rows = ((k, k % 53 - 26, k % 8000, f"☕{k % 9999}-" + "x" * (34 + k % 9)) for k in keys)
        db.executemany("INSERT INTO jobs VALUES(?,?,?,?)", rows)
        if indexed:
            db.execute("CREATE INDEX by_lane ON jobs(lane)")
        db.commit()


class PageCommits(unittest.TestCase):
    def counter(self, path):
        with path.open("rb") as file:
            header = file.read(100)
        self.assertEqual(len(header), 100)
        self.assertEqual(header[24:28], header[92:96])
        return int.from_bytes(header[24:28], "big")

    def compare(self, sql, commits, *, page_size=4096, indexed=True, flags=(), duplicate=False):
        with TemporaryDirectory() as directory:
            reference = Path(directory) / "sqlite.db"
            candidate = Path(directory) / "blood.db"
            create_fixture(reference, page_size, indexed)
            self.assertGreater(reference.stat().st_size, 1536 * 1024)
            shutil.copyfile(reference, candidate)
            expected_counter = self.counter(reference) + commits

            with closing(sqlite3.connect(reference)) as db:
                if duplicate:
                    with self.assertRaisesRegex(sqlite3.IntegrityError, "UNIQUE"):
                        db.executescript(sql)
                else:
                    db.executescript(sql)
            result = subprocess.run(
                [CLI, *flags, str(candidate)], input=sql.encode(), capture_output=True, timeout=15,
            )
            self.assertEqual(result.returncode, int(duplicate), result.stderr)
            if duplicate:
                self.assertIn(b"unique", result.stderr.lower())
            else:
                self.assertEqual(result.stderr, b"")
            self.assertEqual(result.stdout, b"")
            for path in (reference, candidate):
                self.assertEqual(self.counter(path), expected_counter)
            with closing(sqlite3.connect(reference)) as ref, closing(sqlite3.connect(candidate)) as got:
                self.assertEqual(got.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
                self.assertEqual(got.execute("PRAGMA page_size").fetchone(), (page_size,))
                self.assertEqual(got.execute("PRAGMA user_version").fetchone(), (73,))
                self.assertEqual(got.execute("PRAGMA schema_version").fetchone(),
                                 ref.execute("PRAGMA schema_version").fetchone())
                schema = "SELECT type, name, tbl_name, sql FROM sqlite_schema ORDER BY type, name"
                self.assertEqual(got.execute(schema).fetchall(), ref.execute(schema).fetchall())
                rows = "SELECT id, lane, units, note, typeof(lane), typeof(units) FROM jobs ORDER BY id"
                for expected, actual in zip_longest(ref.execute(rows), got.execute(rows)):
                    self.assertEqual(actual, expected)

    def test_integer_index_order_and_table_bounds_across_leaf_groups(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "partitions.db"
            with closing(sqlite3.connect(path)) as db:
                db.executescript("""
                    PRAGMA page_size=4096;
                    PRAGMA auto_vacuum=NONE;
                    CREATE TABLE jobs(id INTEGER PRIMARY KEY, lane INTEGER, note TEXT);
                """)
                db.executemany("INSERT INTO jobs VALUES(?,7,?)", ((i, "x" * 52) for i in range(65536, 119536)))
                db.execute("CREATE INDEX by_lane ON jobs(lane)")
                db.commit()
                root = db.execute("SELECT rootpage FROM sqlite_schema WHERE name='jobs'").fetchone()[0]
            image = path.read_bytes()
            self.assertGreater(len(image), 3 * 1024**2)
            counts, separators = [], []

            def number(at, size):
                return int.from_bytes(image[at:at + size], "big")

            def visit(page):
                at = (page - 1) * 4096
                count = number(at + 3, 2)
                if image[at] == 13:
                    counts.append(count)
                    return
                self.assertEqual(image[at], 5)
                for i in range(count):
                    cell = at + number(at + 12 + 2 * i, 2)
                    visit(number(cell, 4))
                    separators.append(cell + 4)
                visit(number(at + 8, 4))

            visit(root)
            split = (len(counts) + 3) // 4
            right = 65536 + sum(counts[:split])
            command = [CLI, "--sync", "full", str(path)]
            # A one-byte integer key and three-byte rowid give fixed-width index records.
            prefix = bytes.fromhex("07 03 01 03 07")
            left_key, right_key = (prefix + k.to_bytes(3, "big") for k in (right - 1, right))
            a, b = (image.index(key) + len(prefix) for key in (left_key, right_key))
            unordered = bytearray(image)
            unordered[a:a + 3], unordered[b:b + 3] = unordered[b:b + 3], unordered[a:a + 3]
            misplaced = bytearray(image)
            misplaced[separators[split - 1] + 2] ^= 1
            for case, damaged in (("inverted index rowids", unordered), ("misplaced separator", misplaced)):
                with self.subTest(case=case):
                    path.write_bytes(damaged)
                    result = subprocess.run([*command, "DELETE FROM jobs WHERE id=65536"], capture_output=True, timeout=10)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertEqual(path.read_bytes(), damaged)
                    self.assertFalse(Path(f"{path}-journal").exists())
            path.write_bytes(image)
            sql = f"UPDATE jobs SET lane=8 WHERE id BETWEEN {right - 1} AND {right};"
            subprocess.run([*command, sql], check=True, capture_output=True, timeout=10)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
                self.assertEqual(db.execute("SELECT id FROM jobs WHERE lane=8 ORDER BY id").fetchall(),
                                 [(right - 1,), (right,)])

    def test_chained_edits_across_page_sizes(self):
        for size in (512, 1024, 2048, 4096, 8192, 16384, 32768, 65536):
            with self.subTest(page_size=size):
                self.compare(f"""
                    UPDATE jobs SET units=units+1 WHERE id={MIN_ID};
                    INSERT INTO jobs VALUES (1,42,127,'{"x" * (size // 4)}');
                    UPDATE jobs SET lane={MIN_ID}, note='O''Brien 🍵' WHERE id=1;
                    BEGIN;
                    DELETE FROM jobs WHERE id=0;
                    UPDATE jobs SET lane={MAX_ID}, note='final' WHERE id={MAX_ID};
                    COMMIT;
                    INSERT INTO jobs VALUES (0,-3,42000,'replaced');
                """, 5, page_size=size)

    @unittest.skipUnless(sys.platform in ("darwin", "linux"), "requires the rollback journal writer")
    def test_bounded_updates_respect_sqlite_locks_and_preserve_the_inode(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "locked.db"
            create_fixture(path, 4096, True)
            path.chmod(0o640)
            initial = path.read_bytes()
            original = path.stat()
            command = [CLI, str(path), "UPDATE jobs SET units=units+1 WHERE id=0;"]
            journal = Path(f"{path}-journal")
            for begin in ("BEGIN", "BEGIN IMMEDIATE"):
                with self.subTest(begin=begin), closing(sqlite3.connect(path)) as reader:
                    reader.execute(begin)
                    reader.execute("SELECT * FROM jobs LIMIT 1").fetchone()
                    blocked = subprocess.run(command, capture_output=True, timeout=5)
                    self.assertEqual(blocked.returncode, 1)
                    self.assertIn(b"locked", blocked.stderr)
                    self.assertFalse(journal.exists())
                    self.assertEqual(path.read_bytes(), initial)
            subprocess.run(command, check=True, capture_output=True, timeout=5)
            self.assertFalse(journal.exists())
            self.assertEqual(path.stat().st_ino, original.st_ino)
            self.assertEqual(path.stat().st_mode, original.st_mode)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
                self.assertEqual(db.execute("SELECT units FROM jobs WHERE id=0").fetchone(), (1,))

    @unittest.skipUnless(sys.platform in ("darwin", "linux"), "requires the rollback journal writer")
    def test_wide_rows_preserve_raw_bytes_and_validate_unselected_text(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "notes.db"
            text = "雪" * 30 + "\0verified after NUL"
            binary = bytes(range(256))
            with closing(sqlite3.connect(path)) as db:
                db.executescript("""
                    PRAGMA page_size=4096;
                    PRAGMA auto_vacuum=NONE;
                    CREATE TABLE docs(id INTEGER PRIMARY KEY, note TEXT, raw BLOB, lane INTEGER);
                """)
                db.executemany(
                    "INSERT INTO docs VALUES(?,?,?,?)",
                    ((i, f"{i:05d} {text}", binary, i % 11) for i in range(8192)),
                )
                db.execute("CREATE INDEX by_lane ON docs(lane)")
                db.commit()
            command = [CLI, str(path), "UPDATE docs SET lane=17 WHERE id BETWEEN 3000 AND 3255;"]
            initial = path.stat()
            before = self.counter(path)
            subprocess.run(command, capture_output=True, check=True, timeout=10)
            self.assertEqual(path.stat().st_ino, initial.st_ino)
            self.assertEqual(self.counter(path), before + 1)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
                self.assertEqual(db.execute("SELECT count(*) FROM docs WHERE lane=17").fetchone(), (256,))
                expected = ((i, f"{i:05d} {text}", binary, 17 if 3000 <= i <= 3255 else i % 11)
                            for i in range(8192))
                for a, b in zip_longest(expected, db.execute("SELECT * FROM docs ORDER BY id")):
                    self.assertEqual(a, b)

            damaged = bytearray(path.read_bytes())
            end = damaged.index(f"08190 {text}".encode()) + len(f"08190 {text}".encode())
            damaged[end - 1] = 255
            path.write_bytes(damaged)
            result = subprocess.run(command, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 1)
            self.assertIn(b"UTF-8", result.stderr)
            self.assertEqual(path.read_bytes(), damaged)
            self.assertFalse(Path(f"{path}-journal").exists())

    def test_savepoint_then_late_failure_keeps_previous_commits(self):
        self.compare("""
            BEGIN;
            UPDATE jobs SET note='durable' WHERE id=-2;
            SAVEPOINT s;
            DELETE FROM jobs WHERE id=-2;
            UPDATE jobs SET lane=4 WHERE id=2;
            ROLLBACK TO s;
            RELEASE s;
            COMMIT;
            UPDATE jobs SET units=units+17 WHERE id=2;
            BEGIN;
            UPDATE jobs SET note='discard' WHERE id=-2;
            DELETE FROM jobs WHERE id=2;
            INSERT INTO jobs VALUES (4,2,1,'duplicate');
            COMMIT;
        """, 2, duplicate=True)

    def test_overflow_after_a_small_commit_then_more_edits(self):
        for flags in ((), ("--sync", "full")):
            with self.subTest(flags=flags):
                self.compare(f"""
                    UPDATE jobs SET units=units+1 WHERE id=84;
                    INSERT INTO jobs VALUES (85,4,12,'{"q" * 1024}');
                    UPDATE jobs SET note='{"東京" * 1600}' WHERE id=86;
                    BEGIN;
                    DELETE FROM jobs WHERE id=88;
                    UPDATE jobs SET units=units+3 WHERE id=84;
                    UPDATE jobs SET units=units+5 WHERE id=85;
                    UPDATE jobs SET lane=-1000 WHERE id=86;
                    COMMIT;
                """, 4, indexed=False, flags=flags)


if __name__ == "__main__":
    unittest.main()
