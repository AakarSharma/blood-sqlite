import contextlib
import io
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from dataclasses import replace

from run import (
    BenchmarkError,
    Engine,
    Inputs,
    Observation,
    executable,
    markdown,
    options_from,
    prepare_fixtures,
    run_case,
    run_suite,
    sqlite_state,
    summarize,
    validate,
)
from verify import verify_live, verify_report
from workloads import (
    TEAM_COUNT,
    WORKLOAD_VERSION,
    create_database,
    fixture_write_cases,
    read_cases,
    write_cases,
)


class HarnessTests(unittest.TestCase):
    def test_validation_rejects_different_output_and_missing_state(self):
        wanted = Observation(b"1|one\n", 0, b"1|first\n")
        with self.assertRaisesRegex(BenchmarkError, "stdout differs at line 1"):
            validate(wanted, Observation(b"2|two\n", 0), "test", check_state=False)
        with self.assertRaisesRegex(BenchmarkError, "audited database state"):
            validate(wanted, Observation(wanted.stdout, 0), "test", check_state=True)
        with self.assertRaisesRegex(BenchmarkError, "database state differs at line 1"):
            validate(
                wanted,
                Observation(wanted.stdout, 0, b"changed\n"),
                "test",
                check_state=True,
            )

    def test_median_absolute_deviation(self):
        self.assertEqual(
            summarize([10, 90, 30, 20]),
            {"median_ns": 25, "mad_ns": 10, "min_ns": 10, "max_ns": 90},
        )


@unittest.skipUnless(shutil.which("sqlite3"), "requires the SQLite CLI")
class SQLiteFixtureTests(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.engine = Engine("sqlite-reference", executable("sqlite3"), sqlite_cli=True)
        self.rows = 64
        self.creation = create_database(self.rows)
        self.fixtures = prepare_fixtures(
            {self.rows: self.creation}, self.engine, self.root, 10
        )
        self.inputs = Inputs(self.root, self.fixtures, {}, 10)

    def test_memory_preflight_checks_all_rows_with_the_same_timed_output(self):
        case = next(write_cases(self.rows, self.creation))
        checked = run_case(case, self.engine, self.engine, self.inputs, "preflight")
        timed = run_case(case, self.engine, self.engine, self.inputs, "measurement")
        self.assertEqual(checked.stdout, timed.stdout)
        self.assertEqual(len(checked.state.splitlines()), self.rows + TEAM_COUNT)
        self.assertIsNone(timed.state)

    def test_rollback_preserves_all_rows_after_reopening(self):
        case = next(
            case
            for case in fixture_write_cases(self.rows)
            if case.actions.get("rollbacks")
        )
        result = run_case(case, self.engine, self.engine, self.inputs, "preflight")
        original = sqlite_state(
            self.engine, self.fixtures[self.rows].path, 10, "test fixture"
        )
        self.assertEqual(result.state, original)
        updated, deleted, restored_update, restored_delete = result.stdout.splitlines()
        changed = case.actions["events_updated"]
        self.assertEqual(updated, f"{changed}|{changed * 20_011}".encode("ascii"))
        self.assertNotEqual(updated, restored_update)
        self.assertEqual(deleted, b"0")
        self.assertEqual(int(restored_delete), case.actions["events_deleted"])

    def test_read_only_case_catches_fixture_mutation(self):
        case = replace(
            next(read_cases(self.rows)),
            script=b"UPDATE events SET score = 0 WHERE id = 1;\n",
        )
        with self.assertRaisesRegex(BenchmarkError, "changed the read-only fixture"):
            run_case(case, self.engine, self.engine, self.inputs, "preflight")

    def test_cli_and_steady_state_self_test_report(self):
        if shutil.which("cc") is None:
            self.skipTest("requires a C compiler and SQLite development headers")
        options = options_from(
            ["--self-test", "--rows", "8", "--runs", "2", "--warmups", "1"]
        )
        candidate = Engine("sqlite-control", self.engine.executable, sqlite_cli=True)
        with contextlib.redirect_stderr(io.StringIO()):
            report = run_suite(options, (self.engine, candidate))
        self.assertEqual(report["kind"], "sqlite-harness-self-test")
        self.assertEqual(
            [section["scope"] for section in report["sections"]],
            ["cli", "steady-state"],
        )
        cli, steady = report["sections"]
        self.assertEqual(report["config"]["workload_version"], WORKLOAD_VERSION)
        self.assertEqual(len(cli["cases"]), 22)
        self.assertEqual(len(steady["cases"]), 18)
        cli_by_name = {case["name"]: case for case in cli["cases"]}
        steady_by_name = {case["name"]: case for case in steady["cases"]}
        for name in (
            "Top 3 per team",
            "Filtered aggregate",
            "Date bucketing",
            "JSON extraction",
        ):
            with self.subTest(workload=name):
                cli_case = cli_by_name[f"File {name.lower()}"]
                steady_case = steady_by_name[name]
                self.assertEqual(cli_case["sql"], steady_case["sql"])
                self.assertEqual(
                    cli_case["expected_stdout"], steady_case["expected_stdout"]
                )
        for section in (cli, steady):
            for case in section["cases"]:
                first, second, third = case["pairs"]
                self.assertEqual(
                    [pair["phase"] for pair in case["pairs"]],
                    ["warmup", "measurement", "measurement"],
                )
                self.assertEqual(first["order"], second["order"][::-1])
                self.assertEqual(first["order"], third["order"])
                for engine in section["engines"]:
                    label = engine["label"]
                    self.assertEqual(
                        case["timings"][label],
                        summarize([second["ns"][label], third["ns"][label]]),
                    )
        self.assertNotIn(str(self.engine.executable), json.dumps(report))
        self.assertIn("## Steady-state SQL time", markdown(report))
        self.assertEqual(
            verify_report(report),
            {"cases": 40, "warmup_pairs": 40, "measured_pairs": 80},
        )
        verify_live(report, self.engine.executable, exact_fixtures=True)


if __name__ == "__main__":
    unittest.main()
