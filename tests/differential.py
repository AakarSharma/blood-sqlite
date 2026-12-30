"""Compare deterministic SQL scripts with the native SQLite command-line tool."""

import argparse
from dataclasses import dataclass, replace
from itertools import zip_longest
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
from typing import Optional, Tuple


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SEEDS = (0, 1, 42, 20_261_230)
VALUES = (None, -11, -2, 0, 1, 4, 11, "03", "4.5", "no number")
LABELS = (None, "", "a", "A", "alpha", "a_%", "zeta", "O'Brien", " café ", "🧭")
MARKER = re.compile(rb"__differential_step_([0-9]+)__")
EVENT_STATE = "SELECT id, quote(team), typeof(score), quote(score), quote(label) FROM events ORDER BY id"


@dataclass(frozen=True)
class Case:
    name: str
    steps: Tuple[str, ...]
    error: Optional[bytes] = None


@dataclass(frozen=True)
class Result:
    code: Optional[int]
    stdout: bytes
    stderr: bytes


@dataclass(frozen=True)
class Difference:
    reason: str
    step: Optional[int]
    reference: Optional[bytes] = None
    candidate: Optional[bytes] = None


def literal(value):
    if value is None:
        return "NULL"
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    return str(value)


def insert_rows(table, rows):
    values = ["(" + ", ".join(literal(value) for value in row) + ")" for row in rows]
    return f"INSERT INTO {table} VALUES " + ", ".join(values)


def event_fixture(rng):
    ids = list(range(1, 25))
    rng.shuffle(ids)
    return (
        "CREATE TABLE events(id INTEGER PRIMARY KEY, team INT, score NUMERIC, label TEXT)",
        insert_rows(
            "events",
            (
                (
                    event_id,
                    rng.choice((None, 1, 2, 3, 4, 9)),
                    rng.choice(VALUES),
                    rng.choice(LABELS),
                )
                for event_id in ids
            ),
        ),
        "CREATE TABLE teams(id INTEGER PRIMARY KEY, label TEXT NOT NULL)",
        "INSERT INTO teams VALUES (1,'red'), (2,'green'), (3,'blue'), (4,'amber'), (5,'empty')",
    )


def scan_case(seed, rng, fixture, rounds):
    queries = [
        EVENT_STATE,
        "SELECT id, quote(score) FROM events WHERE team IS NULL ORDER BY score, id",
        "SELECT id, quote(score) FROM events WHERE team = '2' AND score >= '0' ORDER BY score DESC, id DESC",
        "SELECT id, quote(label) FROM events WHERE label = 'a' ORDER BY id DESC LIMIT 3 OFFSET 1",
    ]
    for _ in range(rounds):
        team = rng.choice((1, 2, 3, 4, 9))
        low, high = sorted(rng.sample(range(-12, 13), 2))
        label = literal(rng.choice(LABELS))
        start = rng.randint(1, 20)
        limit = rng.randint(1, 9)
        queries.extend(
            (
                f"SELECT id, quote(score) FROM events WHERE team = {team} "
                f"AND score BETWEEN {low} AND {high} ORDER BY score, id LIMIT {limit}",
                f"SELECT id, quote(label) FROM events WHERE label IS {label} "
                f"OR (id >= {start} AND id < {start + 3}) ORDER BY label DESC, id",
                f"SELECT id, quote(team), quote(score) FROM events WHERE id >= {start} "
                f"AND (team IN ({team}, NULL, 9) OR score IS NULL) ORDER BY id DESC LIMIT {limit}",
            ),
        )
    indexes = (
        "CREATE INDEX event_team_score ON events(team, score)",
        "CREATE INDEX event_label ON events(label)",
    )
    return Case(
        f"seed/{seed}/index-scans",
        (
            *fixture,
            *queries,
            *indexes,
            *queries,
            "DROP INDEX event_team_score",
            queries[2],
        ),
    )


def aggregate_case(seed, rng, fixture, rounds):
    queries = [
        "SELECT COUNT(*), COUNT(score), quote(SUM(score)), quote(TOTAL(score)), "
        "quote(MIN(score)), quote(MAX(score)) FROM events WHERE 0",
        "SELECT quote(team), COUNT(*), COUNT(DISTINCT label), quote(MIN(label)), quote(MAX(label)) "
        "FROM events GROUP BY team ORDER BY team",
    ]
    for _ in range(rounds):
        start = rng.randint(1, 19)
        lower_score = rng.choice((-4, 0, 3, 10))
        minimum_group = rng.randint(0, 2)
        queries.extend(
            (
                f"SELECT e.id, quote(t.label) FROM events e LEFT JOIN teams t "
                f"ON t.id = e.team AND e.score >= {lower_score} WHERE e.id >= {start} ORDER BY e.id",
                "SELECT t.id, COUNT(e.id), COUNT(e.score), quote(SUM(e.score)), quote(MAX(e.score)) "
                "FROM teams t LEFT JOIN events e ON e.team = t.id "
                f"AND e.id >= {start} GROUP BY t.id HAVING COUNT(e.id) >= {minimum_group} ORDER BY t.id",
                "SELECT e.id, t.id, quote(e.label) FROM events e INNER JOIN teams t "
                f"ON e.team = t.id WHERE e.id BETWEEN {start} AND {start + 5} ORDER BY e.id, t.id",
            ),
        )
    return Case(
        f"seed/{seed}/joins-aggregates",
        (*fixture, "CREATE INDEX events_by_team ON events(team)", *queries),
    )


def compound_case(seed, rng, fixture, rounds):
    queries = []
    for _ in range(rounds):
        low, high = sorted(rng.sample(range(1, 25), 2))
        team = rng.choice((1, 2, 3, 4, 9))
        offset = rng.randint(0, 3)
        queries.append(
            f"WITH chosen(k, v) AS (SELECT id, score FROM events WHERE id BETWEEN {low} AND {high}), "
            f"combined(k, v) AS (SELECT k, v FROM chosen UNION ALL SELECT id, score FROM events WHERE team = {team}) "
            "SELECT q.k, quote(q.v) FROM (SELECT k, v FROM combined) q "
            f"ORDER BY q.k DESC, q.v LIMIT 12 OFFSET {offset}"
        )
        for operation in ("UNION", "INTERSECT", "EXCEPT"):
            queries.append(
                f"SELECT quote(label) FROM (SELECT label FROM events WHERE id <= {high} {operation} "
                f"SELECT label FROM events WHERE id >= {low}) ORDER BY label"
            )
    return Case(f"seed/{seed}/ctes-compounds", (*fixture, *queries))


def mutation_case(seed, rng, fixture, rounds):
    statements = [*fixture, "CREATE INDEX events_team_score ON events(team, score)"]
    for turn in range(rounds):
        update_id, delete_id = rng.sample(range(1, 25), 2)
        event_id = 25 + turn
        team = rng.randint(1, 4)
        score = rng.randint(-10, 10)
        statements.extend(
            (
                "BEGIN",
                f"UPDATE events SET team = {team}, score = {score} WHERE id = {update_id}",
                "SAVEPOINT outer_step",
                insert_rows("events", [(event_id, team, score, rng.choice(LABELS))]),
                "SAVEPOINT inner_step",
                f"DELETE FROM events WHERE id = {delete_id}",
                EVENT_STATE,
                "ROLLBACK TO inner_step" if turn % 2 == 0 else "RELEASE inner_step",
                f"SELECT id, quote(score) FROM events WHERE team = {team} AND score = {score} ORDER BY id",
                "RELEASE outer_step",
                "COMMIT" if turn % 2 == 0 else "ROLLBACK",
                EVENT_STATE,
            ),
        )
    return Case(f"seed/{seed}/savepoint-mutations", tuple(statements))


def expression_case(seed, rng, rounds):
    numbers = (None, -65, -64, -2, -1, 0, 1, 2, 63, 64, 65)
    queries = []
    for _ in range(rounds):
        a, b, c = (literal(rng.choice(numbers)) for _ in range(3))
        label = literal(rng.choice(LABELS))
        position = rng.randint(-6, 6)
        length = rng.randint(-3, 4)
        queries.extend(
            (
                f"SELECT quote({a} / {b}), quote({a} % {b}), quote({a} << {b}), "
                f"quote({a} >> {b}), quote(~{a} & {b})",
                f"SELECT quote(({a} OR {b}) AND NOT {c}), quote({a} BETWEEN {b} AND {c}), "
                f"quote({a} NOT IN ({b}, {c}, NULL)), quote({a} IS DISTINCT FROM {b})",
                f"SELECT quote(substr({label},{position},{length})), quote(length({label})), "
                f"quote({label} LIKE 'a_%'), quote({label} GLOB '[a-z]*')",
            ),
        )
    return Case(f"seed/{seed}/expressions", tuple(queries))


def generated_cases(seed, rounds):
    rng = random.Random(seed)
    fixture = event_fixture(rng)
    yield scan_case(seed, rng, fixture, rounds)
    yield aggregate_case(seed, rng, fixture, rounds)
    yield compound_case(seed, rng, fixture, rounds)
    yield mutation_case(seed, rng, fixture, rounds)
    yield expression_case(seed, rng, rounds)


def targeted_cases():
    yield Case(
        "target/null-logic",
        (
            "SELECT quote(NULL = NULL), quote(NULL IS NULL), quote(NULL IS NOT DISTINCT FROM NULL), "
            "quote(NULL AND 0), quote(NULL AND 1), quote(NULL OR 1), quote(NULL OR 0)",
            "SELECT quote(2 IN (1,NULL,3)), quote(2 NOT IN (1,NULL,3)), "
            "quote(NULL IN ()), quote(NULL NOT IN ()), quote(3 BETWEEN 1 AND NULL)",
            "SELECT quote(CASE NULL WHEN NULL THEN 'match' ELSE 'other' END), "
            "quote(coalesce(NULL,'')), quote(nullif('a','a')), quote(iif(NULL,'true','false'))",
        ),
    )
    yield Case(
        "target/numeric-boundaries",
        (
            "SELECT 5/2, -5/2, 5%-2, -5%2, typeof(5/2.0), 5/2.0, quote(1/0), quote(1%0)",
            "SELECT typeof(9223372036854775807+1), typeof(-9223372036854775808/-1), "
            "9223372036854775807 < 9223372036854775808.0, -9223372036854775808 = -9223372036854775808.0",
            "SELECT CAST('  +004x' AS INTEGER), CAST('3.0e+5' AS NUMERIC), CAST('foo' AS INTEGER), "
            "CAST('123e+5' AS INTEGER), CAST(-4.75 AS INTEGER), 0xffffffffffffffff",
        ),
    )
    yield Case(
        "target/numeric-cast-precision",
        (
            "SELECT typeof(CAST('2251799813685247.0' AS NUMERIC)), "
            "typeof(CAST('2251799813685248.0' AS NUMERIC))",
        ),
    )
    yield Case(
        "target/sum-real-after-integer-overflow",
        (
            "WITH v(x) AS (SELECT 9223372036854775807 UNION ALL SELECT 1 UNION ALL SELECT 0.0) "
            "SELECT typeof(sum(x)) FROM v",
        ),
    )
    yield Case(
        "target/affinity-and-blobs",
        (
            'CREATE TABLE "odd table"(id INTEGER PRIMARY KEY, "mixed name" NUMERIC, t TEXT, b BLOB)',
            "INSERT INTO \"odd table\" VALUES (1,'001','001',X'00ff'),(2,'3.0e+5',4,X''),(3,'x',NULL,NULL)",
            'SELECT id, typeof("mixed name"), quote("mixed name"), typeof(t), quote(t), quote(b), '
            'length(b) FROM "odd table" ORDER BY id',
            "SELECT id, quote(\"mixed name\" = '1'), quote(t = 4), quote(b = X'00ff') FROM \"odd table\" ORDER BY id",
            'CREATE INDEX [odd index] ON "odd table"("mixed name")',
            'SELECT id, quote(b) FROM "odd table" WHERE "mixed name" = \'1\' ORDER BY id',
        ),
    )
    yield Case(
        "target/text-and-patterns",
        (
            "SELECT quote(substr('t🧭st',2,2)), quote(substr('abcde',-3,-1)), "
            "length('t🧭st'), octet_length('t🧭st'), instr('t🧭st','s')",
            "SELECT quote(trim('bbaaccbb','b')), quote(upper('Åb')), quote(lower('ÅB')), "
            "quote(replace('ababa','ab','X')), quote(quote('O''Brien'))",
            "SELECT 'A_b' LIKE 'a_b', '🧭' LIKE '_', 'abc' GLOB '[a-c]*', "
            "quote(NULL LIKE '%'), 'Å' LIKE 'å', quote(substr(X'01020304',2,2))",
        ),
    )
    yield Case(
        "target/constraints-and-conflicts",
        (
            "CREATE TABLE t(id INTEGER PRIMARY KEY, text TEXT NOT NULL DEFAULT 'default', a INT, b TEXT, UNIQUE(a,b))",
            "INSERT INTO t VALUES (1,'one',1,'k'),(2,'two',2,'k'),(3,'three',NULL,'k'),(4,'four',NULL,'k')",
            "INSERT OR IGNORE INTO t VALUES (5,'ignored',2,'k'),(6,NULL,8,'k'),(7,'accepted',NULL,'k')",
            "SELECT id, quote(text), quote(a), quote(b) FROM t ORDER BY id",
            "INSERT OR REPLACE INTO t VALUES (2,NULL,1,'k')",
            "INSERT INTO t DEFAULT VALUES",
            "SELECT id, quote(text), quote(a), quote(b) FROM t ORDER BY id",
        ),
    )
    yield Case(
        "target/autoincrement-and-counters",
        (
            "CREATE TABLE seq(id INTEGER PRIMARY KEY AUTOINCREMENT, tag TEXT UNIQUE)",
            "INSERT INTO seq(tag) VALUES ('a'),('b')",
            "INSERT OR IGNORE INTO seq(tag) VALUES ('b'),('c')",
            "SELECT last_insert_rowid(), changes(), total_changes()",
            "DELETE FROM seq WHERE tag = 'c'",
            "SAVEPOINT reuse",
            "INSERT INTO seq(tag) VALUES ('discard')",
            "ROLLBACK TO reuse",
            "RELEASE reuse",
            "INSERT INTO seq(tag) VALUES ('keep')",
            "SELECT id, quote(tag) FROM seq ORDER BY id",
            "SELECT last_insert_rowid(), changes(), total_changes()",
        ),
    )
    yield Case(
        "target/nullable-composite-primary-key",
        (
            "CREATE TABLE t(a INT, b TEXT, PRIMARY KEY(a,b))",
            "INSERT INTO t VALUES (NULL,'x'),(NULL,'x'),(3,NULL),(3,NULL),(5,'x')",
            "SELECT rowid, quote(a), quote(b) FROM t ORDER BY rowid",
            "INSERT OR REPLACE INTO t VALUES (5,'x')",
            "SELECT rowid, quote(a), quote(b) FROM t ORDER BY rowid",
        ),
    )
    yield Case(
        "target/default-expressions",
        (
            "CREATE TABLE t(id INTEGER PRIMARY KEY, n NUMERIC DEFAULT (2*3), "
            "tag TEXT DEFAULT ('a' || 'b'), r REAL DEFAULT 2)",
            "INSERT INTO t DEFAULT VALUES",
            "INSERT INTO t(id,r) VALUES (3,5)",
            "SELECT id, typeof(n), quote(n), quote(tag), typeof(r), quote(r) FROM t ORDER BY id",
        ),
    )
    yield Case(
        "target/insert-select-and-atomic-update",
        (
            "CREATE TABLE t(id INTEGER PRIMARY KEY, n INT, m INT)",
            "INSERT INTO t VALUES (1,2,3),(2,NULL,6),(3,8,9)",
            "INSERT INTO t SELECT id+3,n+1,m+1 FROM t ORDER BY id",
            "UPDATE t SET n=m,m=n WHERE id IN (2,4)",
            "SELECT id,quote(n),quote(m) FROM t ORDER BY id",
        ),
    )
    yield Case(
        "target/savepoint-shadowing",
        (
            "CREATE TABLE t(id INTEGER PRIMARY KEY)",
            "SAVEPOINT s",
            "INSERT INTO t VALUES (1)",
            "SAVEPOINT s",
            "INSERT INTO t VALUES (2)",
            "ROLLBACK TO s",
            "SELECT id FROM t ORDER BY id",
            "RELEASE s",
            "INSERT INTO t VALUES (3)",
            "RELEASE s",
            "SELECT id FROM t ORDER BY id",
        ),
    )
    yield Case(
        "target/set-nulls-and-distinct",
        (
            "WITH left_set(n) AS (SELECT NULL UNION ALL SELECT 2 UNION ALL SELECT 2), "
            "right_set(n) AS (SELECT NULL UNION ALL SELECT 3) "
            "SELECT quote(n) FROM left_set UNION SELECT quote(n) FROM right_set ORDER BY 1",
            "WITH candidates(n) AS (SELECT NULL UNION ALL SELECT NULL UNION ALL SELECT 1) "
            "SELECT COUNT(n), COUNT(DISTINCT n), quote(SUM(DISTINCT n)) FROM candidates",
            "SELECT quote(n) FROM (SELECT NULL AS n UNION SELECT 2 INTERSECT SELECT NULL) ORDER BY n",
            "SELECT quote(n) FROM (SELECT NULL AS n UNION ALL SELECT 2 EXCEPT SELECT NULL) ORDER BY n",
        ),
    )
    yield Case(
        "target/cte-main-shadowing",
        (
            "CREATE TABLE t(n)",
            "INSERT INTO t VALUES (1)",
            "WITH t AS (SELECT 2 AS n) SELECT t.n, a.n FROM t, main.t a",
        ),
    )

    yield Case(
        "target/error-unique",
        (
            "CREATE TABLE t(id INTEGER PRIMARY KEY, label TEXT UNIQUE)",
            "INSERT INTO t VALUES (1,'same'),(2,'same')",
        ),
        rb"\bunique\b",
    )
    yield Case(
        "target/error-not-null",
        (
            "CREATE TABLE t(id INTEGER PRIMARY KEY, label TEXT NOT NULL)",
            "INSERT INTO t VALUES (1,NULL)",
        ),
        rb"\bnot null\b",
    )
    yield Case(
        "target/error-rowid-type",
        ("CREATE TABLE t(id INTEGER PRIMARY KEY)", "INSERT INTO t VALUES ('text')"),
        rb"\bdatatype mismatch\b",
    )
    yield Case(
        "target/error-integer-overflow",
        ("SELECT abs(-9223372036854775808)",),
        rb"\binteger overflow\b",
    )
    yield Case(
        "target/error-negated-hex-overflow",
        ("SELECT -0x8000000000000000",),
        rb"\bhex(?:adecimal)?\b",
    )


def render(case, *, markers=True):
    lines = []
    for index, statement in enumerate(case.steps):
        if markers:
            lines.append(f"SELECT '__differential_step_{index}__';")
        lines.append(statement + ";")
    return ("\n".join(lines) + "\n").encode("utf-8")


def invoke(command, script, timeout):
    try:
        result = subprocess.run(
            command, input=script, capture_output=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as error:
        return Result(None, error.stdout or b"", error.stderr or b"")
    return Result(result.returncode, result.stdout, result.stderr)


def status_issue(case, result):
    if result.code is None:
        return "timed out"
    if result.code < 0 or b"blood trap" in result.stderr.lower():
        return "process crashed"
    if case.error is not None:
        if result.code == 0:
            return "accepted a statement SQLite rejects"
        if not re.search(case.error, result.stderr, re.I):
            return "reported a different error"
    elif result.code != 0 or result.stderr:
        return "unexpected execution error"
    marker = f"__differential_step_{len(case.steps) - 1}__\n".encode("ascii")
    if marker not in result.stdout:
        return "did not reach the final statement"
    return None


def first_difference(reference, candidate):
    step = None
    for expected, actual in zip_longest(reference.split(b"\n"), candidate.split(b"\n")):
        if expected != actual:
            return step, expected, actual
        if expected is not None:
            marker = MARKER.fullmatch(expected)
            if marker is not None:
                step = int(marker.group(1))
    return step, None, None


def compare(case, reference, candidate):
    step, expected, actual = first_difference(reference.stdout, candidate.stdout)
    issue = status_issue(case, candidate)
    if issue is not None:
        return Difference(issue, step, expected, actual)
    if reference.stdout != candidate.stdout:
        return Difference("stdout differs", step, expected, actual)
    return None


def evaluate(case, reference_command, candidate_command, timeout):
    script = render(case)
    reference = invoke(reference_command, script, timeout)
    issue = status_issue(case, reference)
    if issue is not None:
        return reference, None, Difference(f"invalid SQLite reference: {issue}", None)
    candidate = invoke(candidate_command, script, timeout)
    return reference, candidate, compare(case, reference, candidate)


def short_reproducer(case, difference, reference, candidate, timeout, minimize):
    def prefix(count):
        error = case.error if count == len(case.steps) else None
        return replace(case, steps=case.steps[:count], error=error)

    def still_fails(probe):
        _, actual, reproduced = evaluate(probe, reference, candidate, timeout)
        expected_step = len(probe.steps) - 1 if difference.step is not None else None
        return (
            actual is not None
            and reproduced is not None
            and reproduced.reason == difference.reason
            and reproduced.step == expected_step
        )

    if difference.step is None:
        start, stop = 1, len(case.steps)
        while start < stop:
            middle = (start + stop) // 2
            if still_fails(prefix(middle)):
                stop = middle
            else:
                start = middle + 1
        short = prefix(start)
    else:
        short = prefix(difference.step + 1)
    if not still_fails(short):
        return case
    if minimize:
        for index in reversed(range(len(short.steps) - 1)):
            proposal = replace(
                short, steps=short.steps[:index] + short.steps[index + 1 :]
            )
            if still_fails(proposal):
                short = proposal
    return short


def print_failure(case, difference, reference_result, candidate_result, reproducer):
    step = (
        f" after statement {difference.step + 1}" if difference.step is not None else ""
    )
    print(f"FAIL {case.name}{step} ({difference.reason})", file=sys.stderr)
    for label, result, line in (
        ("SQLite", reference_result, difference.reference),
        ("Blood", candidate_result, difference.candidate),
    ):
        if result is not None:
            print(f"  {label} exit {result.code}  line {line!r}", file=sys.stderr)
            if result.stderr:
                print(
                    f"  {result.stderr[:400].decode('utf-8', errors='replace').strip()}",
                    file=sys.stderr,
                )
    print(render(reproducer, markers=False).decode("utf-8"), file=sys.stderr, end="\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--candidate",
        default=os.environ.get("BLOOD_SQLITE", str(ROOT / "build" / "blood-sqlite")),
    )
    parser.add_argument(
        "--sqlite", default="sqlite3", help="path to the reference SQLite CLI"
    )
    parser.add_argument(
        "--seed", type=int, action="append", help="random seed, repeat to use several"
    )
    parser.add_argument(
        "--rounds",
        type=int,
        default=8,
        help="number of variations in each generated case",
    )
    parser.add_argument(
        "--case",
        action="append",
        help="run cases with this name prefix, repeat to include others",
    )
    parser.add_argument("--list", action="store_true", help="list selected case names")
    parser.add_argument(
        "--minimize",
        action="store_true",
        help="try removing setup statements from each reproducer",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="validate the suite by using SQLite for both CLIs",
    )
    parser.add_argument(
        "--timeout", type=float, default=15.0, help="timeout per CLI process in seconds"
    )
    options = parser.parse_args(argv)
    if options.rounds < 1 or not 0 < options.timeout < float("inf"):
        parser.error("--rounds and --timeout must be positive")

    seeds = tuple(dict.fromkeys(options.seed or DEFAULT_SEEDS))
    cases = [
        *targeted_cases(),
        *(case for seed in seeds for case in generated_cases(seed, options.rounds)),
    ]
    if options.case:
        cases = [case for case in cases if case.name.startswith(tuple(options.case))]
    if not cases:
        parser.error("no cases match the requested names")
    if options.list:
        print("\n".join(case.name for case in cases))
        return 0

    sqlite = shutil.which(options.sqlite)
    candidate = sqlite if options.self_test else shutil.which(options.candidate)
    if not sqlite or not candidate:
        parser.error("the SQLite and candidate CLI executables must be available")
    reference_command = [sqlite, "-batch", "-bail", "-init", os.devnull, ":memory:"]
    candidate_command = (
        reference_command if options.self_test else [candidate, ":memory:"]
    )

    failed = 0
    for case in cases:
        reference_result, candidate_result, difference = evaluate(
            case,
            reference_command,
            candidate_command,
            options.timeout,
        )
        if difference is not None:
            failed += 1
            reproducer = (
                case
                if candidate_result is None
                else short_reproducer(
                    case,
                    difference,
                    reference_command,
                    candidate_command,
                    options.timeout,
                    options.minimize,
                )
            )
            print_failure(
                case, difference, reference_result, candidate_result, reproducer
            )

    label = "SQLite self-test" if options.self_test else "Blood SQLite differential"
    statements = sum(len(case.steps) for case in cases)
    print(
        f"{label} — {len(cases) - failed}/{len(cases)} cases passed across {statements} SQL statements"
    )
    return int(failed > 0)


if __name__ == "__main__":
    sys.exit(main())
