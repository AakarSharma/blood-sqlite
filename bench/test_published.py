"""Keep each committed table and chart reproducible from the paired samples."""

from pathlib import Path
import unittest
from xml.etree import ElementTree

from plot import render
from run import markdown
from verify import read_report, verify_report


class PublishedReportTests(unittest.TestCase):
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
