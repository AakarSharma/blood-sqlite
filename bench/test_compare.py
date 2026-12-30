from pathlib import Path
import unittest

from compare import markdown
from run import BenchmarkError
from verify import read_report


class RevisionComparisonTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).with_name("results")
        self.original = read_report(self.root / "upstream-m4-pro.json")

    def test_identity_run_cannot_claim_improvement(self):
        body = markdown(self.original, self.original)
        self.assertIn("0 of 85 cases", body)
        self.assertIn("0 of 72 cases", body)
        self.assertEqual(body.count("| 1.00× |"), 157)

    def test_incompatible_reference_is_rejected(self):
        other = read_report(self.root / "apple-m4-pro.json")
        with self.assertRaises(BenchmarkError):
            markdown(self.original, other)
