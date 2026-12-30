"""Reconcile the macOS diagnostics with the verified upstream comparison."""

from itertools import permutations
from pathlib import Path
import unittest

import compare
import file_replace
import footprint
import fullsync
import run
from verify import read_report, verify_report


ROOT = Path(__file__).with_name("results")


class DiagnosticReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = read_report(ROOT / "upstream-m4-pro.json")
        verify_report(cls.main)
        cls.cli = cls.main["sections"][0]
        cls.fixture = {f["rows"]: f for f in cls.main["fixtures"]}

    def read_diagnostic(self, name, render):
        path = ROOT / "diagnostics" / f"{name}-m4-pro.json"
        report = read_report(path)
        self.assertEqual(report["payload_sha256"], run.payload_sha256(report))
        self.assertEqual(render(report), path.with_suffix(".md").read_text(encoding="utf-8"))
        return report

    def test_published_flush_suites(self):
        summary = (ROOT / "README.md").read_text(encoding="utf-8")
        self.check_commit_summary(summary, "upstream-m4-pro.md", self.main)
        for name, mode in (("fullsync", "fullfsync"), ("fsync", "fsync")):
            with self.subTest(mode=mode):
                report = self.read_diagnostic(name, fullsync.markdown)
                self.assertEqual(report["kind"], f"macos-{mode}-suite")
                reference_args = ["-batch", "-bail", "-init", "/dev/null"]
                if mode == "fullfsync":
                    reference_args += ["-cmd", "PRAGMA fullfsync=ON;"]
                blood_args = ["--sync", "fsync"] if mode == "fsync" else []
                self.assertEqual(report["reference_file_arguments"], reference_args + ["data.sqlite"])
                self.assertEqual(report["candidate_file_arguments"], blood_args + ["data.sqlite"])
                suite = report["benchmark"]
                self.assertEqual(suite["source"], self.main["source"])
                self.assertNotEqual(suite["started_at_utc"], self.main["started_at_utc"])
                cli, steady = suite["sections"]
                self.assertEqual(cli["engines"][0]["source_id"], steady["engines"][0]["source_id"])
                for original, repeat in compare.checked_sections(self.main, suite):
                    self.assertEqual(original["engines"], repeat["engines"])
                    for case, other in zip(original["cases"], repeat["cases"]):
                        self.assertNotEqual(case["pairs"], other["pairs"])
                self.check_commit_summary(summary, f"diagnostics/{name}-m4-pro.md", suite)

    def check_commit_summary(self, summary, path, suite):
        cases = [c for section in suite["sections"] for c in section["cases"]]
        writes = [c for c in cases if c["database"] in ("fixture", "new") and c["actions"].get("commits")]
        self.assertEqual((len(cases), len(writes)), (157, 20))
        wins = [sum(c["reference_over_candidate"] > 1 for c in group) for group in (cases, writes)]
        sample = next(c for c in writes if c["name"] == "File small commits" and c["rows"] == 100000)
        times = [sample["timings"][e["label"]]["median_ns"] / 1e6 for e in suite["sections"][0]["engines"]]
        self.assertIn(
            f"({path}) | {wins[0]}/157 | {wins[1]}/20 | {times[0]:.3f} | {times[1]:.3f} |", summary
        )

    def test_published_file_replacements(self):
        report = self.read_diagnostic("replacement", file_replace.markdown)
        self.assertEqual(report["kind"], "macos-file-replacement")
        self.assertIs(report["source"]["working_tree_dirty"], False)
        self.assertEqual((report["warmups"], report["runs"]), (4, 24))
        self.assertEqual([case["bytes"] for case in report["cases"]], [4096, 4194304])
        summary = (ROOT / "README.md").read_text(encoding="utf-8")
        for case in report["cases"]:
            self.assertEqual(len(case["pairs"]), report["warmups"] + report["runs"])
            for i, pair in enumerate(case["pairs"]):
                order = ["fsync", "F_FULLFSYNC"]
                self.assertEqual(pair["order"], order if i % 2 == 0 else order[::-1])
                self.assertEqual(list(pair["ns"]), pair["order"])
                for sample in pair["ns"].values():
                    self.assertEqual(set(sample), set(file_replace.PHASES))
                    for value in sample.values():
                        self.assertIs(type(value), int)
                        self.assertGreater(value, 0)
                    self.assertEqual(sum(sample[k] for k in file_replace.PHASES[:-1]), sample["total"])
            pairs = case["pairs"][report["warmups"]:]
            for policy in file_replace.POLICIES:
                phases = ["total"]
                if case["bytes"] == 4096 and policy == "F_FULLFSYNC":
                    phases += ["file_sync", "directory_sync"]
                for phase in phases:
                    timing = run.summarize([p["ns"][policy][phase] for p in pairs])
                    self.assertIn(f"{timing['median_ns']/1e6:.3f} ms", summary)

    def test_published_peak_rss(self):
        report = self.read_diagnostic("footprint", footprint.markdown)
        self.assertEqual(report["kind"], "macos-cli-peak-rss")
        self.assertEqual(report["source"], self.main["source"])
        for key in ("os", "architecture"):
            self.assertEqual(report[key], self.main["environment"][key])
        for current, primary in zip((report["engines"][0], report["engines"][-1]), self.cli["engines"]):
            self.assertEqual(dict(current, label=primary["label"]), primary)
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
