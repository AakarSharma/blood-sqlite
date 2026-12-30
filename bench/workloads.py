"""Deterministic datasets and SQL shared by the benchmarked CLIs."""

from dataclasses import dataclass, replace
from random import Random
from typing import Dict, Iterable, Iterator, Optional


DEFAULT_SIZES = (1_000, 5_000, 20_000)
QUICK_SIZES = (128, 1_024)
BASE_WORKLOAD_VERSION = 1
WORKLOAD_VERSION = 2
WORKLOAD_VERSIONS = (BASE_WORKLOAD_VERSION, WORKLOAD_VERSION)
MIN_ROWS = 8
TEAM_COUNT = 32
BUCKET_COUNT = 128
INSERT_BATCH_SIZE = 128
LABEL_PREFIXES = ("cedar", "elm", "maple", "oak", "pine", "spruce")

STATE_SQL = b"""\
SELECT id, label FROM teams ORDER BY id;
SELECT id, bucket, score, active, team_id, label FROM events ORDER BY id;
"""
SUMMARY_SQL = "SELECT COUNT(*), SUM(id), SUM(score) FROM events;"


@dataclass(frozen=True)
class Case:
    name: str
    rows: Optional[int]
    database: str
    script: bytes
    actions: Dict[str, int]
    writes: bool = False
    steady_probe: bytes = b""


def sql(statements: Iterable[str]) -> bytes:
    return ("\n".join(statements) + "\n").encode("ascii")


def event_values(event_id: int) -> str:
    bucket = event_id * 17 % BUCKET_COUNT
    score = event_id * 97 % 10_007
    active = int(event_id % 5 != 0)
    team_id = event_id * 7 % TEAM_COUNT + 1
    prefix = LABEL_PREFIXES[event_id % len(LABEL_PREFIXES)]
    label = f"{prefix}-{event_id % 233:03d}"
    return f"({event_id}, {bucket}, {score}, {active}, {team_id}, '{label}')"


def insert_events(first_id: int, last_id: int) -> Iterator[str]:
    for start in range(first_id, last_id + 1, INSERT_BATCH_SIZE):
        stop = min(start + INSERT_BATCH_SIZE, last_id + 1)
        values = ", ".join(event_values(event_id) for event_id in range(start, stop))
        yield f"INSERT INTO events VALUES {values};"


def create_database(rows: int) -> bytes:
    team_values = ", ".join(
        f"({team_id}, 'team-{team_id:02d}')" for team_id in range(1, TEAM_COUNT + 1)
    )
    return sql(
        [
            "BEGIN;",
            "CREATE TABLE teams (id INTEGER PRIMARY KEY, label TEXT);",
            "CREATE TABLE events (id INTEGER PRIMARY KEY, bucket INTEGER, score INTEGER, "
            "active INTEGER, team_id INTEGER, label TEXT);",
            f"INSERT INTO teams VALUES {team_values};",
            *insert_events(1, rows),
            "CREATE INDEX events_by_bucket ON events(bucket);",
            "COMMIT;",
        ]
    )


def read_cases(rows: int, workload_version: int = WORKLOAD_VERSION) -> Iterator[Case]:
    probes = Random(486_217)
    hit_count = miss_count = 200
    hits_and_misses = []
    for miss in range(1, miss_count + 1):
        hit = probes.randrange(1, rows + 1)
        hits_and_misses.extend(
            [
                f"SELECT id, score, label FROM events WHERE id = {hit};",
                f"SELECT id, score, label FROM events WHERE id = {rows + miss};",
            ]
        )

    yield Case(
        "Key hits and misses",
        rows,
        "fixture",
        sql(hits_and_misses),
        {"key_hits": hit_count, "key_misses": miss_count},
    )

    secondary_lookups = 32
    yield Case(
        "Secondary index",
        rows,
        "fixture",
        sql(
            f"SELECT id, score FROM events WHERE bucket = {index * 19 % BUCKET_COUNT} "
            "ORDER BY id;"
            for index in range(secondary_lookups)
        ),
        {"indexed_lookups": secondary_lookups},
    )

    range_lookups = 24
    range_width = min(128, rows)
    range_starts = [
        probes.randrange(1, rows - range_width + 2) for _ in range(range_lookups)
    ]
    yield Case(
        "Primary key ranges",
        rows,
        "fixture",
        sql(
            f"SELECT id, score FROM events WHERE id >= {start} "
            f"AND id <= {start + range_width - 1} ORDER BY id;"
            for start in range_starts
        ),
        {"range_lookups": range_lookups, "rows_per_range": range_width},
    )

    aggregate_queries = 8
    yield Case(
        "Aggregate",
        rows,
        "fixture",
        sql(
            ["SELECT COUNT(*), SUM(score), MIN(score), MAX(score) FROM events;"]
            * aggregate_queries
        ),
        {"queries": aggregate_queries},
    )

    filter_queries = 12
    yield Case(
        "Numeric filter",
        rows,
        "fixture",
        sql(
            "SELECT COUNT(*), SUM(score) FROM events "
            f"WHERE active = 1 AND score >= {starting_score} AND score <= {starting_score + 500};"
            for starting_score in range(0, filter_queries * 700, 700)
        ),
        {"queries": filter_queries},
    )

    yield Case(
        "Text filter",
        rows,
        "fixture",
        sql(
            [
                f"SELECT COUNT(*), SUM(LENGTH(label)) FROM events WHERE label LIKE '{prefix}-%';"
                for prefix in LABEL_PREFIXES
            ]
            + [
                "SELECT COUNT(*), SUM(LENGTH(label)) FROM events "
                f"WHERE SUBSTR(label, 1, {len(prefix)}) = '{prefix}';"
                for prefix in LABEL_PREFIXES
            ]
        ),
        {"like_queries": len(LABEL_PREFIXES), "substring_queries": len(LABEL_PREFIXES)},
    )

    group_queries = 8
    yield Case(
        "Group by",
        rows,
        "fixture",
        sql(
            [
                "SELECT team_id, COUNT(*), SUM(score) FROM events GROUP BY team_id ORDER BY team_id;"
            ]
            * group_queries
        ),
        {"queries": group_queries},
    )

    join_queries = 16
    yield Case(
        "Inner join",
        rows,
        "fixture",
        sql(
            "SELECT events.id, teams.label, events.score FROM events "
            "INNER JOIN teams ON teams.id = events.team_id "
            f"WHERE events.id >= {start} AND events.id <= {start + range_width - 1} "
            "ORDER BY events.id;"
            for start in range_starts[:join_queries]
        ),
        {"queries": join_queries, "rows_per_join": range_width},
    )

    sort_queries = 8
    sort_limit = 32
    yield Case(
        "Sort with limit",
        rows,
        "fixture",
        sql(
            [
                f"SELECT id, score, label FROM events ORDER BY score DESC, id ASC LIMIT {sort_limit};"
            ]
            * sort_queries
        ),
        {"queries": sort_queries, "limit": sort_limit},
    )

    if workload_version >= 2:
        yield from analytical_read_cases(rows)


def analytical_read_cases(rows: int) -> Iterator[Case]:
    team_limit = 3
    yield Case(
        "Top 3 per team",
        rows,
        "fixture",
        sql(
            [
                "WITH ranked AS (SELECT team_id, id, score, "
                "ROW_NUMBER() OVER (PARTITION BY team_id ORDER BY score DESC, id) AS team_rank FROM events) "
                f"SELECT team_id, id, score FROM ranked WHERE team_rank <= {team_limit} ORDER BY team_id, team_rank;"
            ]
        ),
        {"queries": 1, "limit_per_team": team_limit},
    )

    filtered_queries = 2
    yield Case(
        "Filtered aggregate",
        rows,
        "fixture",
        sql(
            [
                "SELECT team_id, COUNT(*) FILTER (WHERE active), SUM(score) FILTER (WHERE active) "
                "FROM events GROUP BY team_id ORDER BY team_id;"
            ]
            * filtered_queries
        ),
        {"queries": filtered_queries},
    )

    epoch_seconds = 1_704_067_200
    event_step_seconds = 900
    yield Case(
        "Date bucketing",
        rows,
        "fixture",
        sql(
            [
                f"SELECT date({epoch_seconds} + id * {event_step_seconds}, 'unixepoch') AS day, COUNT(*), SUM(score) "
                "FROM events GROUP BY 1 ORDER BY 1;"
            ]
        ),
        {"queries": 1, "timestamp_step_seconds": event_step_seconds},
    )

    document = "'{\"metrics\":{\"score\":' || score || ',\"active\":' || active || '}}'"
    yield Case(
        "JSON extraction",
        rows,
        "fixture",
        sql([f"SELECT SUM(json_extract({document}, '$.metrics.score')) FROM events;"]),
        {"queries": 1, "documents_extracted": rows},
    )


def write_cases(rows: int, creation_script: bytes) -> Iterator[Case]:
    yield Case(
        "Memory bulk insert",
        rows,
        "memory",
        creation_script + sql([SUMMARY_SQL]),
        {"events_inserted": rows, "teams_inserted": TEAM_COUNT, "commits": 1},
        writes=True,
    )
    yield Case(
        "File bulk create",
        rows,
        "new",
        creation_script,
        {"events_inserted": rows, "teams_inserted": TEAM_COUNT, "commits": 1},
        writes=True,
    )


def fixture_write_cases(rows: int) -> Iterator[Case]:
    appended_rows = 256
    yield Case(
        "Bulk append",
        rows,
        "fixture",
        sql(["BEGIN;", *insert_events(rows + 1, rows + appended_rows), "COMMIT;"]),
        {"events_inserted": appended_rows, "commits": 1},
        writes=True,
        steady_probe=sql(
            [f"SELECT COUNT(*), SUM(score) FROM events WHERE id > {rows};"]
        ),
    )

    commits = 4
    changes = []
    for transaction in range(1, commits + 1):
        changes.extend(
            [
                "BEGIN;",
                f"UPDATE events SET score = {20_000 + transaction} WHERE id = {transaction};",
                f"DELETE FROM events WHERE id = {rows - transaction + 1};",
                f"INSERT INTO events VALUES {event_values(rows + transaction)};",
                "COMMIT;",
            ]
        )
    yield Case(
        "Small commits",
        rows,
        "fixture",
        sql(changes),
        {
            "events_inserted": commits,
            "events_updated": commits,
            "events_deleted": commits,
            "commits": commits,
        },
        writes=True,
        steady_probe=sql(
            [
                f"SELECT id, score FROM events WHERE id <= {commits} ORDER BY id;",
                f"SELECT id, score FROM events WHERE id >= {rows - commits + 1} ORDER BY id;",
            ]
        ),
    )

    affected_rows = min(256, rows // 8)
    first_id = (rows - affected_rows) // 2 + 1
    last_id = first_id + affected_rows - 1
    row_range = f"id >= {first_id} AND id <= {last_id}"
    yield Case(
        "Indexed update commit",
        rows,
        "fixture",
        sql(
            [
                "BEGIN;",
                f"UPDATE events SET bucket = {BUCKET_COUNT} WHERE {row_range};",
                "COMMIT;",
            ]
        ),
        {"events_updated": affected_rows, "commits": 1},
        writes=True,
        steady_probe=sql(
            [f"SELECT COUNT(*) FROM events WHERE bucket = {BUCKET_COUNT};"]
        ),
    )
    yield Case(
        "Range delete commit",
        rows,
        "fixture",
        sql(["BEGIN;", f"DELETE FROM events WHERE {row_range};", "COMMIT;"]),
        {"events_deleted": affected_rows, "commits": 1},
        writes=True,
        steady_probe=sql([f"SELECT COUNT(*) FROM events WHERE {row_range};"]),
    )

    rollback_rows = min(32, rows // 8)
    updated_probe = (
        f"SELECT COUNT(*), SUM(score) FROM events WHERE id <= {rollback_rows};"
    )
    deleted_probe = (
        f"SELECT COUNT(*) FROM events WHERE id >= {rows - rollback_rows + 1};"
    )
    yield Case(
        "Update and delete rollback",
        rows,
        "fixture",
        sql(
            [
                "BEGIN;",
                f"UPDATE events SET score = 20011 WHERE id <= {rollback_rows};",
                f"DELETE FROM events WHERE id >= {rows - rollback_rows + 1};",
                updated_probe,
                deleted_probe,
                "ROLLBACK;",
                updated_probe,
                deleted_probe,
            ]
        ),
        {
            "events_updated": rollback_rows,
            "events_deleted": rollback_rows,
            "rollbacks": 1,
        },
        writes=True,
    )


def make_cases(
    fixtures: Dict[int, bytes], workload_version: int = WORKLOAD_VERSION
) -> Iterator[Case]:
    yield Case(
        "Startup and constant query", None, "memory", b"SELECT 1;\n", {"queries": 1}
    )
    for rows, creation_script in fixtures.items():
        yield from write_cases(rows, creation_script)
        for case in fixture_write_cases(rows):
            yield replace(case, name=f"File {case.name.lower()}")
        for case in read_cases(rows, workload_version):
            yield replace(case, name=f"File {case.name.lower()}")
        yield Case(
            "File reopen and key hit",
            rows,
            "fixture",
            sql([f"SELECT id, score, label FROM events WHERE id = {rows};"]),
            {"key_hits": 1},
        )


def make_steady_cases(
    fixtures: Dict[int, bytes], workload_version: int = WORKLOAD_VERSION
) -> Iterator[Case]:
    for rows in fixtures:
        for case in read_cases(rows, workload_version):
            yield replace(case, database="preloaded")
        for case in fixture_write_cases(rows):
            yield replace(
                case, database="preloaded", script=case.script + case.steady_probe
            )
