import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from footprint import MeteredEngine, peak_rss, previous_build
from run import BenchmarkError, Engine


class FootprintTests(unittest.TestCase):
    def test_rejects_a_mislabeled_earlier_executable(self):
        report = Path(__file__).with_name("results") / "upstream-m4-pro.json"
        with self.assertRaisesRegex(BenchmarkError, "Earlier Blood binary hash"):
            previous_build(Path(sys.executable), report)

    def test_read_maximum_rss_instead_of_peak_footprint(self):
        output = """\
              0.02 real        0.00 user        0.00 sys
              2621440  maximum resident set size
              1048576  peak memory footprint
        """
        self.assertEqual(peak_rss(output), 2621440)
        for invalid in ("", "23  peak memory footprint", "0 maximum resident set size"):
            with self.assertRaises(BenchmarkError):
                peak_rss(invalid)

    def test_validation_cannot_overwrite_the_rss_log(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "record"
            plain = Engine("sqlite3", Path("sqlite3"), True)
            wrapped = MeteredEngine("sqlite3", plain.executable, True, path)
            expected = ["sqlite3", "-batch", "-bail", "-init", os.devnull, "test.db"]
            self.assertEqual(
                wrapped.command("test.db", None),
                ["/usr/bin/time", "-l", "-o", str(path), *expected],
            )
            path.touch()
            self.assertEqual(wrapped.command("test.db", None), expected)
