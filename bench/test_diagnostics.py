"""Reconcile the macOS diagnostics with the verified upstream comparison."""

from itertools import permutations
from pathlib import Path
import unittest

import footprint
import fullsync
import run
from verify import check_case, read_report, verify_report
from workloads import create_database


ROOT = Path(__file__).with_name("results")


class DiagnosticReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = read_report(ROOT / "upstream-m4-pro.json")
        verify_report(cls.main)
        cls.cli = cls.main["sections"][0]
        cls.cases = {(c["name"], c["rows"]): c for c in cls.cli["cases"]}
        cls.fixture = {f["rows"]: f for f in cls.main["fixtures"]}

    def read_diagnostic(self, name, render):
        path = ROOT / "diagnostics" / f"{name}-m4-pro.json"
        report = read_report(path)
        self.assertEqual(report["payload_sha256"], run.payload_sha256(report))
        self.assertEqual(report["source"], self.main["source"])
        for key in ("os", "architecture"):
            self.assertEqual(report[key], self.main["environment"][key])
        for current, primary in zip((report["engines"][0], report["engines"][-1]), self.cli["engines"]):
            self.assertEqual(dict(current, label=primary["label"]), primary)
        self.assertEqual(render(report), path.with_suffix(".md").read_text(encoding="utf-8"))
        return report

    def test_published_file_writes(self):
        config = self.main["config"]
        scripts = {n: create_database(n) for n in config["row_counts"]}
        generated = fullsync.file_cases(scripts)
        self.assertEqual(len(generated), 24)
        for name, mode in (("fullsync", "fullfsync"), ("fsync", "fsync")):
            with self.subTest(mode=mode):
                report = self.read_diagnostic(name, fullsync.markdown)
                self.assertEqual(report["kind"], f"macos-{mode}-file-writes")
                settings = report["config"]
                for key in ("workload_version", "row_counts", "warmup_pairs", "measurement_pairs"):
                    self.assertEqual(settings[key], config[key])
                self.assertEqual(settings["clock"], "perf_counter_ns")
                reference_args = ["-batch", "-bail", "-init", "/dev/null"]
                if mode == "fullfsync":
                    reference_args += ["-cmd", "PRAGMA fullfsync=ON;"]
                blood_args = ["--sync", "fsync"] if mode == "fsync" else []
                self.assertEqual(settings["reference_arguments"], reference_args + ["data.sqlite"])
                self.assertEqual(settings["candidate_arguments"], blood_args + ["data.sqlite"])
                self.assertEqual([f["rows"] for f in report["fixtures"]], config["row_counts"])
                for fixture in report["fixtures"]:
                    original = self.fixture[fixture["rows"]]
                    for key in ("sha256", "state", "settings"):
                        self.assertEqual(fixture[key], original[key])
                labels = [e["label"] for e in report["engines"]]
                self.assertEqual(len(set(labels)), 2)
                self.assertEqual(len(report["cases"]), len(generated))
                for i, (item, case) in enumerate(zip(report["cases"], generated)):
                    check_case(item, case, labels, config["warmup_pairs"], config["measurement_pairs"], i)
                    original = self.cases[case.name, case.rows]
                    for key in ("expected_stdout", "expected_write_state"):
                        self.assertEqual(item[key], original[key])

    def test_published_peak_rss(self):
        report = self.read_diagnostic("footprint", footprint.markdown)
        self.assertEqual(report["kind"], "macos-cli-peak-rss")
        self.assertEqual(report["rows"], 100000)
        self.assertEqual(report["workload_version"], self.main["config"]["workload_version"])
        self.assertEqual(report["fixture_sha256"], self.fixture[report["rows"]]["sha256"])
        self.assertIs(report["earlier_source"]["working_tree_dirty"], False)
        self.assertEqual(report["earlier_source"]["git_revision"], "fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a")
        self.assertEqual(report["engines"][1]["executable_sha256"],
                         "69ae6aa057bfff48094df6fc25e5dde00bac17498d8667e37dcfb7c0df173b5f")
        labels = [e["label"] for e in report["engines"]]
        self.assertEqual(labels, ["sqlite3", "blood-sqlite-earlier", "blood-sqlite"])
        orders = list(permutations(labels))
        self.assertEqual(report["runs"], len(orders))
        originals = [c for c in self.cli["cases"] if c["rows"] in (None, report["rows"])]
        self.assertEqual(len(originals), 22)
        self.assertEqual(len(report["cases"]), len(originals))
        for i, (item, original) in enumerate(zip(report["cases"], originals)):
            for key in ("name", "rows", "sql", "expected_stdout"):
                self.assertEqual(item[key], original[key])
            self.assertEqual(len(item["samples"]), len(orders))
            for j, pair in enumerate(item["samples"]):
                self.assertEqual(tuple(pair["order"]), orders[(i + j) % len(orders)])
                self.assertEqual(list(pair["bytes"]), pair["order"])
                for value in pair["bytes"].values():
                    self.assertIs(type(value), int)
                    self.assertGreater(value, 0)
