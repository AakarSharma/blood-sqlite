"""Verify explicit, offline WAL snapshot reads with SQLite-generated main/log pairs."""

from contextlib import closing
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite"))
QUERY = "SELECT id,tag,length(body) FROM items ORDER BY id; PRAGMA integrity_check;"
INITIAL = "1|initial|20\nok\n"
FINAL = "1|updated|20\n2|second|8800\nok\n"


def u32(data, offset):
    return struct.unpack_from(">I", data, offset)[0]


def checksummed(data, little=True):
    """Generate independent test vectors for the two WAL word orders."""
    data = bytearray(data)
    struct.pack_into(">I", data, 0, 0x377F0682 if little else 0x377F0683)
    stride = 24 + u32(data, 8)
    first = second = 0

    def add(block):
        nonlocal first, second
        for a, b in struct.iter_unpack("<II" if little else ">II", block):
            first = (first + a + second) & 0xFFFFFFFF
            second = (second + b + first) & 0xFFFFFFFF

    add(data[:24])
    struct.pack_into(">II", data, 24, first, second)
    for start in range(32, len(data), stride):
        add(data[start:start+8])
        add(data[start+24:start+stride])
        struct.pack_into(">II", data, start + 16, first, second)
    return data


class WalSnapshot(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.main = self.root / "copy.db"
        self.wal = self.root / "detached.wal"

    def fixture(self, size=512, *, schema_in_wal=False, restart=False, shrink=False):
        with tempfile.TemporaryDirectory(dir=self.root) as source:
            path = Path(source) / "fixture.db"
            log = Path(str(path) + "-wal")
            with closing(sqlite3.connect(path)) as db:
                db.execute(f"PRAGMA page_size={size}")
                schema = """
                    CREATE TABLE items(id INTEGER PRIMARY KEY, tag TEXT UNIQUE, body BLOB);
                    INSERT INTO items VALUES(1,'initial',zeroblob(20));
                """
                if not schema_in_wal:
                    db.executescript(schema)
                self.assertEqual(db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
                db.execute("PRAGMA wal_autocheckpoint=0")
                if schema_in_wal:
                    db.executescript(schema)
                db.execute("PRAGMA user_version=7")
                previous = log.stat().st_size
                db.executescript("""
                    BEGIN;
                    UPDATE items SET tag='updated';
                    INSERT INTO items VALUES(2,'second',zeroblob(8800));
                    PRAGMA user_version=8;
                    COMMIT;
                """)
                if restart:
                    self.assertEqual(db.execute("PRAGMA wal_checkpoint(RESTART)").fetchone()[0], 0)
                    db.execute("PRAGMA user_version=9")
                if shrink:
                    db.executescript("DELETE FROM items WHERE id=2; VACUUM;")
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                self.main.write_bytes(path.read_bytes())
                self.wal.write_bytes(log.read_bytes())
        return previous

    def cli(self, *args, sql=QUERY, success=True):
        result = subprocess.run(
            [CLI, *args], input=sql, text=True, capture_output=True, timeout=20, check=False,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertGreater(result.returncode, 0, result.stderr)
            self.assertNotIn("blood trap", result.stderr)
            self.assertIn("Error:", result.stderr)
        return result.stdout

    def snapshot(self, sql=QUERY, *, success=True):
        return self.cli("--readonly", "--wal-snapshot", self.wal, self.main, sql=sql, success=success)

    def test_all_page_sizes_and_both_checksum_orders(self):
        for shift in range(9, 17):
            size = 1 << shift
            self.fixture(size, schema_in_wal=True)
            main, wal = self.main.read_bytes(), self.wal.read_bytes()
            self.assertEqual(u32(wal, 8), size)
            for little in (True, False):
                with self.subTest(size=size, little=little):
                    image = checksummed(wal, little)
                    self.wal.write_bytes(image)
                    self.assertEqual(self.snapshot(), FINAL)
                    self.assertEqual(self.main.read_bytes(), main)
                    self.assertEqual(self.wal.read_bytes(), image)
                    self.assertEqual(set(self.root.iterdir()), {self.main, self.wal})

    def test_only_complete_committed_frames_are_visible(self):
        previous = self.fixture()
        wal = self.wal.read_bytes()
        stride = u32(wal, 8) + 24
        self.assertGreater(len(wal) - previous, stride)
        self.assertEqual(u32(wal, previous + 4), 0)
        commit = next(i for i in range(previous, len(wal), stride) if u32(wal, i+4))
        for end in (0, 32, previous, previous + 12, previous + stride, commit + stride - 1):
            with self.subTest(end=end):
                self.wal.write_bytes(wal[:end])
                self.assertEqual(self.snapshot(), INITIAL)
        self.wal.write_bytes(wal)
        self.assertEqual(self.snapshot(), FINAL)
        self.assertEqual(self.snapshot("PRAGMA user_version;"), "8\n")

    def test_reset_skips_stale_frames_and_vacuum_shrinks_database(self):
        self.fixture(restart=True)
        wal = self.wal.read_bytes()
        stride = u32(wal, 8) + 24
        self.assertTrue(any(wal[i+8:i+16] != wal[16:24] for i in range(32, len(wal), stride)))
        self.assertEqual(self.snapshot(), FINAL)
        self.assertEqual(self.snapshot("PRAGMA user_version;"), "9\n")
        self.fixture(shrink=True)
        wal = self.wal.read_bytes()
        sizes = [u32(wal, i+4) for i in range(32, len(wal), stride)]
        self.assertLess(sizes[-1], max(sizes))
        self.assertEqual(self.snapshot(), "1|updated|20\nok\n")

    def test_bad_headers_salts_checksums_and_frame_geometry_fail_closed(self):
        self.fixture()
        wal = self.wal.read_bytes()
        for end in (1, 16, 31):
            self.wal.write_bytes(wal[:end])
            self.snapshot(success=False)
        for offset in (0, 4, 8, 12, 16, 23, 24, 31, 40, 47, 48, 55, 56, len(wal) - 1):
            with self.subTest(offset=offset):
                bad = bytearray(wal)
                bad[offset] ^= 1
                self.wal.write_bytes(bad)
                self.snapshot(success=False)
                self.assertEqual(self.wal.read_bytes(), bad)
        for at, number in ((32, 0), (32, 0xFFFFFFFF), (36, 0xFFFFFFFF), (36, 1000000)):
            with self.subTest(at=at, number=number):
                bad = bytearray(wal)
                struct.pack_into(">I", bad, at, number)
                self.wal.write_bytes(checksummed(bad))
                self.snapshot(success=False)
        self.fixture(4096)
        self.wal.write_bytes(wal)
        self.snapshot(success=False)

    def test_explicit_readonly_only_no_sql_or_filesystem_writes(self):
        self.fixture()
        files = {p: p.read_bytes() for p in self.root.iterdir()}
        for args in (
            ("--readonly", self.main),
            ("--wal-snapshot", self.wal, self.main),
            ("--readonly", "--wal-snapshot", self.wal),
            ("--readonly", "--wal-snapshot", self.wal, ":memory:"),
            ("--readonly", "--wal-snapshot", self.main, self.main),
            ("--readonly", "--wal-snapshot", self.root / "absent", self.main),
            ("--readonly", "--wal-snapshot", self.wal, self.root / "absent"),
            ("--readonly", "--wal-snapshot", self.wal, "--wal-snapshot", self.wal, self.main),
        ):
            with self.subTest(args=args):
                self.cli(*args, success=False)
        for sql in ("PRAGMA user_version=2;", "DELETE FROM items;", "DROP TABLE items;",
                    "BEGIN; INSERT INTO items VALUES(4,'new',NULL); COMMIT;"):
            with self.subTest(sql=sql):
                self.snapshot(sql, success=False)
        self.assertEqual(files, {p: p.read_bytes() for p in self.root.iterdir()})

    def test_explicit_adjacent_log_and_unrelated_sidecars(self):
        self.fixture()
        for base in (self.main, self.wal):
            for suffix in ("-wal", "-journal", "-shm"):
                sidecar = Path(str(base) + suffix)
                sidecar.write_bytes(b"keep")
                self.snapshot(success=False)
                self.assertEqual(sidecar.read_bytes(), b"keep")
                sidecar.unlink()
        self.wal = self.wal.rename(Path(str(self.main) + "-wal"))
        self.assertEqual(self.snapshot(), FINAL)
        self.cli("--readonly", self.main, success=False)
        Path(str(self.main) + "-shm").touch()
        self.snapshot(success=False)

    @unittest.skipUnless(os.name == "posix", "requires symlinks and hardlinks")
    def test_aliases_and_oversized_pairs(self):
        self.fixture()
        for path in (self.main, self.wal):
            with self.subTest(path=path):
                original = path.rename(path.with_suffix(".source"))
                path.symlink_to(original)
                self.snapshot(success=False)
                path.unlink()
                os.link(original, path)
                self.snapshot(success=False)
                path.unlink()
                original.rename(path)
        with self.wal.open("r+b") as f:
            f.truncate(1 << 30)
        self.snapshot(success=False)

    def test_rollback_mode_or_invalid_main_rejected(self):
        self.fixture()
        main = self.main.read_bytes()
        for image in (b"", main[:-1], main[:18] + b"\x01\x01" + main[20:], b"invalid" + main[7:]):
            self.main.write_bytes(image)
            self.snapshot(success=False)


if __name__ == "__main__":
    unittest.main()
