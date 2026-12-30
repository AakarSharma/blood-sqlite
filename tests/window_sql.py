"""Compare window functions over frames, peers, NULLs and partitions with SQLite."""

from itertools import product
from math import isclose
import os
from pathlib import Path
import shutil
import subprocess
import unittest
import warnings


ROOT = Path(__file__).resolve().parents[1]
BLOOD = os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite"))
SQLITE = shutil.which(os.environ.get("SQLITE3", "sqlite3"))
FIXTURE = """
CREATE TABLE t(id INTEGER PRIMARY KEY, g, x);
INSERT INTO t VALUES
(1,1,3),(2,1,1),(3,1,1),(4,2,2),(5,2,4),(6,2,NULL),(7,1,-4),(8,3,NULL),(9,2,2);
"""
FUNCTIONS = (
    "row_number()", "dense_rank()", "rank()", "percent_rank()", "cume_dist()",
    "ntile(2)", "ntile(4)", "ntile(17)", "lag(id)", "lag(id,-1,41)",
    "lead(id,2,555)", "first_value(id)", "nth_value(id,2)", "last_value(id)",
    "sum(x)", "sum(x) FILTER (WHERE id%2=1)", "count(*)", "min(x)", "max(x)",
    "group_concat(id)", "avg(x)", "total(x)",
)
PARTITIONS = ("", "PARTITION BY g", "PARTITION BY g, x%2")
ORDERS = ("", "ORDER BY x", "ORDER BY id DESC", "ORDER BY x DESC, id")
FRAMES = (
    "", "RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW",
    "ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING",
    "ROWS UNBOUNDED PRECEDING", "ROWS 3 PRECEDING",
    "ROWS BETWEEN 2 PRECEDING AND 1 FOLLOWING",
    "ROWS BETWEEN 2 FOLLOWING AND UNBOUNDED FOLLOWING",
    "ROWS BETWEEN 2 PRECEDING AND 1 PRECEDING",
    "ROWS BETWEEN 1 PRECEDING AND 2 PRECEDING",
    "ROWS BETWEEN 2 FOLLOWING AND 1 FOLLOWING",
    "ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING",
    "ROWS BETWEEN UNBOUNDED PRECEDING AND 2 PRECEDING",
    "ROWS BETWEEN UNBOUNDED PRECEDING AND 1 FOLLOWING",
    "ROWS CURRENT ROW",
)


def query_results(executable, queries):
    script = FIXTURE + "\n".join(queries)
    run = subprocess.run(
        [executable, ":memory:"], input=script, capture_output=True, text=True, timeout=45
    )
    if run.returncode != 0:
        raise AssertionError(f"{executable} failed near line {len(run.stdout.splitlines())}: {run.stderr[:400]}")
    return run.stdout.splitlines()


@unittest.skipUnless(SQLITE, "requires the SQLite CLI")
class WindowTests(unittest.TestCase):
    def check_filtered_frames(self, queries, reference, observed):
        marker = "sum(x) FILTER (WHERE id%2=1)"
        frame = "ROWS BETWEEN 2 FOLLOWING AND UNBOUNDED FOLLOWING"
        tests = [i for i, query in enumerate(queries) if marker in query and frame in query]
        equivalents = [
            queries[i].replace(marker, "sum(CASE WHEN id%2=1 THEN x END)") for i in tests
        ]
        expected = query_results(SQLITE, equivalents)
        self.assertEqual(expected, query_results(BLOOD, equivalents))
        discrepancies = set()
        for j, index in enumerate(tests):
            for row in range(9):
                direct = index * 9 + row
                via_case = expected[j * 9 + row]
                self.assertEqual(observed[direct], via_case, queries[index])
                if reference[direct] != via_case:
                    discrepancies.add(direct)
        if discrepancies:
            version = query_results(SQLITE, ["SELECT sqlite_version();"])[0]
            self.assertEqual((version, len(discrepancies)), ("3.55.0", 21))
            warnings.warn(
                "SQLite 3.55.0 FILTER and CASE disagree on 21 following-frame rows. "
                "Blood matches CASE on each. See docs/windows.md.",
                stacklevel=2,
            )
        return discrepancies

    def test_window_matrix(self):
        queries = [
            f"SELECT id, {fn} OVER ({part} {order} {frame}) FROM t ORDER BY id;"
            for fn, part, order, frame in product(FUNCTIONS, PARTITIONS, ORDERS, FRAMES)
        ]
        expected = query_results(SQLITE, queries)
        observed = query_results(BLOOD, queries)
        self.assertEqual(len(expected), len(queries) * 9)
        self.assertEqual(len(expected), len(observed))
        disputed = self.check_filtered_frames(queries, expected, observed)
        for i, (native, candidate) in enumerate(zip(expected, observed)):
            if native == candidate or i in disputed:
                continue
            query = queries[i // 9]
            if query.startswith(("SELECT id, percent_rank(", "SELECT id, cume_dist(", "SELECT id, avg(")):
                expected_id, expected_value = native.split("|")
                actual_id, actual_value = candidate.split("|")
                if expected_id == actual_id and "." in expected_value and "." in actual_value:
                    if isclose(float(expected_value), float(actual_value), rel_tol=6e-15):
                        continue
            self.fail(f"{query}\nSQLite returned {native!r}, Blood returned {candidate!r}.")

    def test_grouped_and_named_windows_in_views(self):
        queries = [
            """CREATE VIEW v AS
               SELECT g, sum(x) AS amount,
                      rank() OVER w AS position, sum(sum(x)) OVER w AS running,
                      count(*) FILTER(WHERE x IS NULL) AS missing
               FROM t GROUP BY g WINDOW w AS (ORDER BY sum(x) DESC, g);""",
            "SELECT * FROM v ORDER BY position;",
            "SELECT id, x, lag(id) OVER a, lead(id) OVER b FROM t "
            "WINDOW a AS (ORDER BY id DESC), b AS (PARTITION BY g ORDER BY id) ORDER BY id;",
        ]
        self.assertEqual(query_results(BLOOD, queries), query_results(SQLITE, queries))


if __name__ == "__main__":
    unittest.main()
