import contextlib
from copy import deepcopy
import hashlib
import io
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from run import (
    BenchmarkError,
    Engine,
    executable,
    options_from,
    payload_sha256,
    run_suite,
)
from verify import read_report, verify_live, verify_report
from workloads import BASE_WORKLOAD_VERSION, WORKLOAD_VERSION


@unittest.skipUnless(shutil.which("sqlite3"), "requires the native SQLite CLI")
class VerifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sqlite = executable("sqlite3")
        cls.engines = (
            Engine("sqlite-reference", cls.sqlite, sqlite_cli=True),
            Engine("sqlite-control", cls.sqlite, sqlite_cli=True),
        )
        options = options_from(
            [
                "--self-test",
                "--cli-only",
                "--rows",
                "8",
                "--runs",
                "2",
                "--warmups",
                "1",
            ]
        )
        with contextlib.redirect_stderr(io.StringIO()):
            cls.original = run_suite(options, cls.engines)

    def setUp(self):
        self.report = deepcopy(self.original)
        self.startup = self.report["sections"][0]["cases"][0]

    def reseal(self):
        self.report["payload_sha256"] = payload_sha256(self.report)

    def test_pair_modification_breaks_payload_checksum(self):
        self.startup["pairs"][1]["ns"]["sqlite-reference"] += 1
        with self.assertRaisesRegex(BenchmarkError, "payload checksum differs"):
            verify_report(self.report)

    def test_recomputes_timing_statistics_and_ratio(self):
        self.startup["timings"]["sqlite-reference"]["median_ns"] += 1
        self.reseal()
        with self.assertRaisesRegex(BenchmarkError, "statistics differ"):
            verify_report(self.report)
        self.startup["timings"] = deepcopy(
            self.original["sections"][0]["cases"][0]["timings"]
        )
        self.startup["reference_over_candidate"] += 0.1
        self.reseal()
        with self.assertRaisesRegex(BenchmarkError, "median ratio differs"):
            verify_report(self.report)

    def test_checks_case_pair_counts_and_pair_order(self):
        pair = self.startup["pairs"].pop()
        self.reseal()
        with self.assertRaisesRegex(BenchmarkError, "pair count differs"):
            verify_report(self.report)
        self.startup["pairs"].append(pair)
        pair["order"].reverse()
        self.reseal()
        with self.assertRaisesRegex(BenchmarkError, "invalid phase, number, or order"):
            verify_report(self.report)
        pair["order"].reverse()
        self.report["sections"][0]["cases"].pop()
        self.reseal()
        with self.assertRaisesRegex(BenchmarkError, "Missing or unexpected cases"):
            verify_report(self.report)

    def test_regenerates_sql_and_operation_counts(self):
        self.startup["sql"]["sha256"] = "0" * 64
        self.reseal()
        with self.assertRaisesRegex(
            BenchmarkError, "SQL digest or statement count differs"
        ):
            verify_report(self.report)
        self.startup["sql"] = self.original["sections"][0]["cases"][0]["sql"]
        self.startup["actions"]["queries"] += 1
        self.reseal()
        with self.assertRaisesRegex(
            BenchmarkError, "workload identity or operation counts differ"
        ):
            verify_report(self.report)

    def test_native_sqlite_rejects_resealed_output_digest(self):
        self.startup["expected_stdout"]["sha256"] = "0" * 64
        self.reseal()
        verify_report(self.report)
        with self.assertRaisesRegex(BenchmarkError, "Live stdout digest differs"):
            verify_live(self.report, self.sqlite)

    def test_unversioned_legacy_report_still_verifies(self):
        options = options_from(
            [
                "--self-test",
                "--cli-only",
                "--rows",
                "8",
                "--runs",
                "2",
                "--warmups",
                "0",
                "--workload-version",
                str(BASE_WORKLOAD_VERSION),
            ]
        )
        with contextlib.redirect_stderr(io.StringIO()):
            legacy = run_suite(options, self.engines)
        self.assertEqual(
            legacy["config"].pop("workload_version"), BASE_WORKLOAD_VERSION
        )
        legacy["payload_sha256"] = payload_sha256(legacy)
        self.assertEqual(verify_report(legacy)["cases"], 18)
        verify_live(legacy, self.sqlite, exact_fixtures=True)

    def test_workload_version_cannot_be_missing_from_extended_report(self):
        self.assertEqual(
            self.report["config"].pop("workload_version"), WORKLOAD_VERSION
        )
        self.reseal()
        with self.assertRaisesRegex(BenchmarkError, "Missing or unexpected cases"):
            verify_report(self.report)
        self.report["config"]["workload_version"] = WORKLOAD_VERSION + 1
        self.reseal()
        with self.assertRaisesRegex(BenchmarkError, "Unsupported workload version"):
            verify_report(self.report)


class ReportFileTests(unittest.TestCase):
    def test_trusted_file_digest_and_duplicate_fields_are_checked(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            duplicate = b'{"name": "first", "name": "second"}'
            path.write_bytes(duplicate)
            with self.assertRaisesRegex(
                BenchmarkError, "does not match the supplied SHA-256"
            ):
                read_report(path, "0" * 64)
            with self.assertRaisesRegex(BenchmarkError, "Duplicate JSON field"):
                read_report(path, hashlib.sha256(duplicate).hexdigest())


if __name__ == "__main__":
    unittest.main()
