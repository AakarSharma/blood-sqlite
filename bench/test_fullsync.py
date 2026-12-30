"""Each comparison changes one engine's flush request."""

from pathlib import Path
import unittest

from fullsync import FsyncBlood, FullSyncSQLite, file_cases
from run import BenchmarkError, Engine
from workloads import create_database


class FullSyncTests(unittest.TestCase):
    def test_file_policies_do_not_change_in_memory_invocations(self):
        for engine in (
            FullSyncSQLite("sqlite3", Path("sqlite3"), True),
            FsyncBlood("blood-sqlite", Path("blood-sqlite")),
        ):
            ordinary = Engine(engine.label, engine.executable, engine.sqlite_cli)
            self.assertEqual(engine.command(":memory:", None), ordinary.command(":memory:", None))
            self.assertNotEqual(engine.command("db.sqlite", None), ordinary.command("db.sqlite", None))

    def test_fsync_mode_preserves_blood_input_and_rejects_steady_state(self):
        sync = FsyncBlood("candidate", Path("blood-sqlite"))
        self.assertEqual(sync.command("fixture", None), ["blood-sqlite", "--sync", "fsync", "fixture"])
        with self.assertRaises(BenchmarkError):
            sync.command("fixture", Path("setup.sql"))

    def test_connection_option_preserves_the_cli_flags(self):
        sqlite = Engine("reference", Path("sqlite3"), True)
        sync = FullSyncSQLite("reference", sqlite.executable, True)
        self.assertEqual(
            sync.command("fixture", None),
            [*sqlite.command("fixture", None)[:-1], "-cmd", "PRAGMA fullfsync=ON;", "fixture"],
        )
        with self.assertRaises(BenchmarkError):
            sync.command("fixture", Path("setup.sql"))

    def test_all_file_modifiers_including_rollback_are_repeated(self):
        cases = file_cases({1024: create_database(1024)})
        self.assertEqual(
            [case.name for case in cases],
            [
                "File bulk create",
                "File bulk append",
                "File small commits",
                "File indexed update commit",
                "File range delete commit",
                "File update and delete rollback",
            ],
        )
        self.assertTrue(all(case.rows == 1024 for case in cases))
        self.assertEqual(cases[-1].actions["rollbacks"], 1)
