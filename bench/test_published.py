"""Keep each committed table and chart reproducible from the paired samples."""

from itertools import combinations
from pathlib import Path
import unittest
from xml.etree import ElementTree

from disk_summary import markdown as file_commit_table, summarize_case
from plot import render
from run import markdown
from verify import BenchmarkError, read_report, verify_report


class PublishedReportTests(unittest.TestCase):
    def test_disk_table_uses_only_balanced_measurements(self):
        labels = ["ref", "candidate"]
        pairs = [
            {"phase": "measurement", "order": labels[::1 if i % 2 else -1],
             "ns": {"ref": 10 + i, "candidate": 10}}
            for i in range(20)
        ]
        case = {"rows": 42, "name": "sample", "pairs": pairs}
        estimate = summarize_case(case, labels)
        self.assertEqual(estimate[1], (19, 1, 0))
        pairs.insert(0, {"phase": "warmup", "order": labels, "ns": {"ref": 1, "candidate": 10**6}})
        self.assertEqual(summarize_case(case, labels), estimate)
        pairs[-1]["order"] = pairs[-2]["order"]
        with self.assertRaisesRegex(BenchmarkError, "unbalanced"):
            summarize_case(case, labels)
        pairs.pop()
        with self.assertRaisesRegex(BenchmarkError, "even count"):
            summarize_case(case, labels)

    def test_public_file_commit_intervals_match_the_pairs(self):
        root = Path(__file__).with_name("results")
        summary = (root / "README.md").read_text(encoding="utf-8")
        for tag in ("upstream", "apple", "homebrew"):
            with self.subTest(reference=tag):
                report = read_report(root / f"{tag}-m4-pro.json")
                self.assertIn(file_commit_table(report), summary)

    def test_public_counts_agree_with_medians(self):
        root = Path(__file__).with_name("results")
        readme = (root.parents[1] / "README.md").read_text(encoding="utf-8")
        summary = (root / "README.md").read_text(encoding="utf-8")
        versions = ("upstream", "apple", "homebrew")
        reports = [read_report(root / f"{tag}-m4-pro.json") for tag in versions]

        def faster(cases):
            return sum(case["reference_over_candidate"] > 1 for case in cases)

        for tag, report in zip(versions, reports):
            cli, memory = (faster(s["cases"]) for s in report["sections"])
            line = next(row for row in readme.splitlines() if f"(bench/results/{tag}-m4-pro.md)" in row)
            self.assertIn(f"| {memory}/72 | {cli}/85 | {cli + memory}/157 |", line)

        for rows in reports[0]["config"]["row_counts"]:
            totals = []
            for scope in ("cli", "steady-state"):
                for report in reports:
                    section = next(s for s in report["sections"] if s["scope"] == scope)
                    cases = [c for c in section["cases"] if c["rows"] == rows]
                    totals.append(f"{faster(cases)} of {len(cases)}")
            self.assertIn(f"| {rows:,} | " + " | ".join(totals) + " |", summary)

    def test_m4_reports_use_identical_candidates_and_logical_inputs(self):
        root = Path(__file__).with_name("results")
        builds = {"upstream": "3.55.0", "apple": "3.51.0", "homebrew": "3.53.4"}
        reports = []
        for name, version in builds.items():
            report = read_report(root / f"{name}-m4-pro.json")
            reports.append(report)
            cli, steady = report["sections"]
            self.assertEqual(cli["engines"][0]["version"], version)
            self.assertEqual(report["config"]["row_counts"], [1000, 5000, 20000, 100000])
            self.assertEqual(report["config"]["measurement_pairs"], 20)
            self.assertEqual(report["config"]["warmup_pairs"], 4)
            self.assertEqual(len(cli["cases"]), 85)
            self.assertEqual(len(steady["cases"]), 72)
            self.assertEqual(
                cli["engines"][0]["source_id"], steady["engines"][0]["source_id"]
            )
        for left, right in combinations(reports, 2):
            with self.subTest(
                first=left["sections"][0]["engines"][0]["version"],
                second=right["sections"][0]["engines"][0]["version"],
            ):
                self.check_comparable(left, right)

    def check_comparable(self, left, right):
        for key in ("source", "blood_compiler", "environment", "config"):
            self.assertEqual(left[key], right[key])
        for one, two in zip(left["fixtures"], right["fixtures"]):
            for key in ("rows", "creation_sql", "state"):
                self.assertEqual(one[key], two[key])
        for one, two in zip(left["sections"], right["sections"]):
            self.assertEqual(one["engines"][1], two["engines"][1])
            self.assertNotEqual(
                one["engines"][0]["source_id"], two["engines"][0]["source_id"]
            )
            self.assertEqual(len(one["cases"]), len(two["cases"]))
            for a, b in zip(one["cases"], two["cases"]):
                for key in (
                    "name",
                    "rows",
                    "actions",
                    "sql",
                    "expected_stdout",
                    "expected_write_state",
                ):
                    self.assertEqual(a[key], b[key], (a["name"], a["rows"], key))

    def test_published_tables_and_charts(self):
        root = Path(__file__).with_name("results")
        reports = [root / f"{tag}-m4-pro.json" for tag in ("upstream", "apple", "homebrew")]
        self.assertTrue(reports, "Missing benchmark data")
        for filename in reports:
            with self.subTest(filename=filename.name):
                report = read_report(filename)
                verify_report(report)
                self.assertEqual(report["kind"], "blood-sqlite-vs-sqlite")
                self.assertIs(report["source"]["working_tree_dirty"], False)
                self.assertTrue(report["source"]["git_revision"])
                self.assertTrue(report["blood_compiler"])
                table = filename.with_suffix(".md").read_text(encoding="utf-8")
                chart = filename.with_suffix(".svg").read_text(encoding="utf-8")
                self.assertEqual(markdown(report), table)
                self.assertEqual(render(report), chart)
                self.assertEqual(
                    ElementTree.fromstring(chart).tag, "{http://www.w3.org/2000/svg}svg"
                )


if __name__ == "__main__":
    unittest.main()
