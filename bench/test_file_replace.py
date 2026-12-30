"""Check the independent file replacement control without requiring macOS."""

import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
import unittest

import file_replace


class FileReplacement(unittest.TestCase):
    def test_sync_order_and_content(self):
        steps = []
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "target"
            target.write_bytes(b"old")

            def inspect(fd):
                steps.append((stat.S_ISDIR(os.fstat(fd).st_mode), target.read_bytes()))

            sample = file_replace.replace(root, b"new", inspect)
            self.assertEqual(steps, [(False, b"old"), (True, b"new")])
            self.assertEqual(list(root.iterdir()), [target])
            self.assertEqual(sum(sample[k] for k in file_replace.PHASES[:-1]), sample["total"])

    def test_sync_error_aborts_before_rename(self):
        def unsupported(fd):
            raise OSError("unsupported")

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "target"
            target.write_bytes(b"old")
            with self.assertRaisesRegex(OSError, "unsupported"):
                file_replace.replace(root, b"new", unsupported)
            self.assertEqual(target.read_bytes(), b"old")
