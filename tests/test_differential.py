import unittest
from unittest.mock import patch

from differential import (
    Case,
    Difference,
    Result,
    compare,
    generated_cases,
    render,
    short_reproducer,
)


class DifferentialHarnessTests(unittest.TestCase):
    def test_seed_regenerates_identical_scripts(self):
        first = tuple(generated_cases(42, 3))
        self.assertEqual(first, tuple(generated_cases(42, 3)))
        self.assertNotEqual(render(first[0]), render(next(generated_cases(43, 3))))

    def test_mismatch_maps_empty_value_to_its_statement(self):
        case = Case("results", ("SELECT 1", "SELECT ''", "SELECT 3"))
        prefix = b"__differential_step_0__\n1\n__differential_step_1__\n"
        suffix = b"__differential_step_2__\n3\n"
        reference = Result(0, prefix + b"\n" + suffix, b"")
        candidate = Result(0, prefix + suffix, b"")
        difference = compare(case, reference, candidate)
        self.assertEqual(difference.reason, "stdout differs")
        self.assertEqual(difference.step, 1)
        self.assertEqual(difference.reference, b"")

    def test_expected_error_requires_its_category_and_reaching_its_statement(self):
        case = Case(
            "error", ("CREATE TABLE t(id)", "INSERT INTO t VALUES (1)"), rb"unique"
        )
        initial = b"__differential_step_0__\n"
        complete = initial + b"__differential_step_1__\n"
        reference = Result(1, complete, b"UNIQUE constraint failed")
        wrong_category = Result(1, complete, b"Syntax error")
        too_early = Result(1, initial, b"UNIQUE constraint failed")
        self.assertEqual(
            compare(case, reference, wrong_category).reason,
            "reported a different error",
        )
        self.assertEqual(
            compare(case, reference, too_early).reason,
            "did not reach the final statement",
        )

    def test_minimizer_removes_only_statements_unneeded_to_reproduce(self):
        create = "CREATE TABLE t(id)"
        failure = "SELECT id FROM t"
        case = Case("reproduce", (create, "SELECT 1", failure, "SELECT 2"))
        difference = Difference("stdout differs", 2)

        def evaluate(probe, *_):
            if create in probe.steps and probe.steps[-1] == failure:
                return (
                    None,
                    Result(0, b"", b""),
                    Difference("stdout differs", len(probe.steps) - 1),
                )
            return None, None, None

        with patch("differential.evaluate", side_effect=evaluate):
            reduced = short_reproducer(case, difference, [], [], 1, minimize=True)
        self.assertEqual(reduced.steps, (create, failure))


if __name__ == "__main__":
    unittest.main()
