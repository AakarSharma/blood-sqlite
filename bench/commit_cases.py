"""Deterministic, independently modelled jobs for the disk commit experiment."""

from dataclasses import dataclass
import hashlib
from random import Random

from run import describe_sql
from verify import require


VERSION = 2
TABLE = "CREATE TABLE jobs(id INTEGER PRIMARY KEY, lane INTEGER, units INTEGER, note TEXT)"
INDEX = "CREATE INDEX jobs_lane ON jobs(lane)"
AUDIT_SQL = (
    b"PRAGMA integrity_check;\n"
    b"SELECT type,name,tbl_name,sql FROM sqlite_schema ORDER BY type,name;\n"
    b"SELECT id,quote(lane),quote(units),typeof(note),hex(note) FROM jobs ORDER BY id;\n"
)


@dataclass(frozen=True)
class Fixture:
    name: str
    rows: int
    page_size: int
    indexed: bool
    setup: bytes
    state: dict

    def description(self):
        return {
            "name": self.name, "rows": self.rows, "page_size": self.page_size,
            "indexed": self.indexed, "setup": describe_sql(self.setup), "state": self.state,
        }


@dataclass(frozen=True)
class Case:
    name: str
    fixture: str
    indexed: bool
    script: bytes
    actions: dict
    state: dict

    def description(self):
        return {
            "name": self.name, "fixture": self.fixture, "indexed": self.indexed,
            "sql": describe_sql(self.script), "actions": self.actions, "state": self.state,
        }


def quoted(value):
    return "'" + value.replace("'", "''") + "'"


def random_row(rng):
    owner = rng.choice(("José", "O'Brien", "Mina", "雪", "Ada", "Félix"))
    note = f"{owner}-{rng.getrandbits(32):08x}-" + "x" * rng.randrange(25)
    return rng.randrange(16, 112), rng.randrange(1000, 9000), note


def generated_rows(seed, count):
    rng = Random(f"commit-data:{seed}:{count}")
    return {key: random_row(rng) for key in range(1, count + 1)}


def state(rows, indexed):
    """Expected SQLite audit output derived from the rows, without executing SQL."""
    digest = hashlib.sha256()
    if indexed:
        digest.update(f"index|jobs_lane|jobs|{INDEX}\n".encode())
    digest.update(f"table|jobs|jobs|{TABLE}\n".encode())
    for key in sorted(rows):
        lane, units, note = rows[key]
        digest.update(f"{key}|{lane}|{units}|text|{note.encode().hex().upper()}\n".encode())
    return {"rows": len(rows), "sha256": digest.hexdigest()}


def script(lines):
    return (";\n".join(lines) + ";\n").encode()


def literal(key, row):
    lane, units, note = row
    return f"({key},{lane},{units},{quoted(note)})"


def create(rows, indexed):
    lines = ["BEGIN", TABLE]
    for start in range(1, len(rows) + 1, 96):
        keys = range(start, min(start + 96, len(rows) + 1))
        lines.append("INSERT INTO jobs VALUES " + ",".join(literal(k, rows[k]) for k in keys))
    if indexed:
        lines.append(INDEX)
    return script(lines + ["COMMIT"])


def edit(seed, fixture, initial, operation):
    # Align point keys and payloads across the page-size, index and transaction controls.
    rng = Random(f"commit-keys:{seed}:{fixture.rows}")
    keys = rng.sample(range(1, fixture.rows + 1), 32)
    rows = initial.copy()
    lines = []
    commits = 1
    if operation in ("point", "batch", "autocommit"):
        for key in keys[:1 if operation == "point" else 5]:
            lane, units, note = rows[key]
            rows[key] = lane, units + 29, note
            lines.append(f"UPDATE jobs SET units=units+29 WHERE id={key}")
        if operation == "autocommit":
            commits = len(lines)
    elif operation in ("batch-32", "autocommit-32"):
        for key in keys:
            lane, units, note = rows[key]
            rows[key] = lane + 1, units + 29, note
            lines.append(f"UPDATE jobs SET lane=lane+1,units=units+29 WHERE id={key}")
        if operation == "autocommit-32":
            commits = len(lines)
    elif operation in ("index-fixed", "index-wide"):
        delta = 1 if operation == "index-fixed" else 4000
        for key in keys:
            lane, units, note = rows[key]
            rows[key] = lane + delta, units, note
            lines.append(f"UPDATE jobs SET lane=lane+{delta} WHERE id={key}")
    elif operation == "by-lane":
        target = rows[keys[0]][0]
        lines.append(f"UPDATE jobs SET units=units+7 WHERE lane={target}")
        for key, (lane, units, note) in initial.items():
            if lane == target:
                rows[key] = lane, units + 7, note
    elif operation == "grow-text":
        for key in keys[:8]:
            lane, units, note = rows[key]
            expanded = note + " • reviewed" * rng.randrange(80, 145)
            rows[key] = lane, units, expanded
            lines.append(f"UPDATE jobs SET note={quoted(expanded)} WHERE id={key}")
    elif operation == "delete":
        start = rng.randrange(1, fixture.rows - 96)
        lines.append(f"DELETE FROM jobs WHERE id>={start} AND id<{start + 96}")
        for key in range(start, start + 96):
            del rows[key]
    elif operation == "mixed":
        commits = 3
        for i in range(commits):
            key, removed, added = keys[i * 3:i * 3 + 3]
            added += fixture.rows
            lane, units, note = rows[key]
            rows[key] = lane, units - 3, note
            del rows[removed]
            rows[added] = random_row(rng)
            lines.extend([
                "BEGIN", f"UPDATE jobs SET units=units-3 WHERE id={key}",
                f"DELETE FROM jobs WHERE id={removed}",
                "INSERT INTO jobs VALUES " + literal(added, rows[added]), "COMMIT",
            ])
    else:
        raise ValueError(operation)

    if commits == 1:
        lines = ["BEGIN", *lines, "COMMIT"]
    actions = {
        "inserted": sum(key not in initial for key in rows),
        "deleted": sum(key not in rows for key in initial),
        "updated": sum(key in initial and initial[key] != row for key, row in rows.items()),
        "commits": commits,
    }
    expected = state(rows, fixture.indexed)
    require(expected != fixture.state, f"{operation} leaves its fixture unchanged")
    return Case(f"{fixture.name}/{operation}", fixture.name, fixture.indexed,
                script(lines), actions, expected)


def plan(seed, smoke=False):
    """Return one complete plan. No timing-dependent case selection."""
    fresh = [(12288, True), (49152, False)]
    controls = ("point", "batch", "autocommit", "by-lane", "mixed", "batch-32", "autocommit-32")
    indexed = ("index-fixed", "index-wide")
    shapes = [
        ("small", 1536, 1024, True, ("grow-text", "mixed", *indexed)),
        ("plain", 12288, 4096, False, controls),
        ("queue", 12288, 4096, True, (*controls, *indexed, "delete", "grow-text")),
        ("wide-page", 12288, 16384, True, indexed),
        ("large", 120000, 4096, True, ("index-fixed", "mixed")),
        ("archive", 180000, 8192, False, ("point", "delete")),
    ]
    if smoke:
        fresh = [(192, True)]
        shapes = [
            ("plain", 192, 4096, False, ("autocommit",)),
            ("queue", 384, 1024, True, ("index-wide", "mixed")),
        ]

    fixtures, cases = {}, []
    for n, has_index in fresh:
        rows = generated_rows(seed, n)
        actions = {"inserted": n, "updated": 0, "deleted": 0, "commits": 1}
        cases.append(Case("new/indexed" if has_index else "new/plain", "",
                          has_index, create(rows, has_index), actions, state(rows, has_index)))
    for name, n, page, has_index, operations in shapes:
        rows = generated_rows(seed, n)
        setup = script([f"PRAGMA page_size={page}"]) + create(rows, has_index)
        fixture = Fixture(name, n, page, has_index, setup, state(rows, has_index))
        fixtures[name] = fixture
        cases.extend(edit(seed, fixture, rows, op) for op in operations)
    return fixtures, cases
