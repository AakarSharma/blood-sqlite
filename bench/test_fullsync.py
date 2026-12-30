"""Both macOS diagnostics explicitly select the requested file flush policy."""

import os
from pathlib import Path
import unittest

from fullsync import FullSyncSQLite, file_cases, markdown, policy_engines
from run import BenchmarkError, Engine
from workloads import create_database


class FullSyncTests(unittest.TestCase):
    def test_modes_apply_explicit_flags_only_to_files(self):
        sqlite = Engine("sqlite3", Path("sqlite3"), True)
        full = FullSyncSQLite("sqlite3", sqlite.executable, True)
        blood = Engine("blood-sqlite", Path("blood-sqlite"))
        for suite in (False, True):
            for mode, policy in (("fullfsync", "full"), ("fsync", "fsync")):
                with self.subTest(suite=suite, mode=mode):
                    reference, candidate = policy_engines(mode, suite, sqlite, full, blood.executable)
                    flags = ["-cmd", "PRAGMA fullfsync=ON;"] if mode == "fullfsync" else []
                    self.assertEqual(
                        reference.command("fixture", None),
                        ["sqlite3", "-batch", "-bail", "-init", os.devnull, *flags, "fixture"],
                    )
                    self.assertEqual(candidate.command("fixture", None),
                                     ["blood-sqlite", "--sync", policy, "fixture"])
                    for engine, ordinary in ((reference, sqlite), (candidate, blood)):
                        self.assertEqual(engine.command(":memory:", None),
                                         ordinary.command(":memory:", None))
                    with self.assertRaises(BenchmarkError):
                        candidate.command("fixture", Path("setup.sql"))
        with self.assertRaises(BenchmarkError):
            full.command("fixture", Path("setup.sql"))
        with self.assertRaises(BenchmarkError):
            policy_engines("unknown", True, sqlite, full, blood.executable)

    def test_report_rejects_missing_or_swapped_flags(self):
        sqlite = ["-batch", "-bail", "-init", os.devnull]
        full = sqlite + ["-cmd", "PRAGMA fullfsync=ON;"]
        for mode, reference, candidate in (
            ("fullfsync", full, []),
            ("fullfsync", full, ["--sync", "fsync"]),
            ("fullfsync", sqlite, ["--sync", "full"]),
            ("fsync", sqlite, []),
            ("fsync", sqlite, ["--sync", "full"]),
            ("fsync", full, ["--sync", "fsync"]),
        ):
            with self.subTest(mode=mode, reference=reference, candidate=candidate):
                arguments = {
                    "reference_arguments": reference + ["data.sqlite"],
                    "candidate_arguments": candidate + ["data.sqlite"],
                }
                with self.assertRaisesRegex(BenchmarkError, "file arguments"):
                    markdown({"kind": f"macos-{mode}-file-writes", "config": arguments})
                with self.assertRaisesRegex(BenchmarkError, "file arguments"):
                    markdown({
                        "kind": f"macos-{mode}-suite",
                        "reference_file_arguments": arguments["reference_arguments"],
                        "candidate_file_arguments": arguments["candidate_arguments"],
                    })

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
