"""Keep each committed table and chart reproducible from the paired samples."""

from itertools import combinations
from pathlib import Path
import unittest
from xml.etree import ElementTree

from plot import render
from run import markdown
from verify import read_report, verify_report


class PublishedReportTests(unittest.TestCase):
    def test_m4_reports_use_identical_candidates_and_logical_inputs(self):
        root = Path(__file__).with_name("results")
        reports = [read_report(filename) for filename in sorted(root.glob("*-m4-pro.json"))]
        self.assertGreaterEqual(len(reports), 2)
        for report in reports:
            cli, steady = report["sections"]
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
        reports = sorted(Path(__file__).with_name("results").glob("*.json"))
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
