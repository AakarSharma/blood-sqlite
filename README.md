# Blood SQLite

[![Test](https://github.com/AakarSharma/blood-sqlite/actions/workflows/test.yml/badge.svg)](https://github.com/AakarSharma/blood-sqlite/actions/workflows/test.yml)

An experimental SQL engine written from scratch in [Blood](https://github.com/anomalyco/blood). It parses SQL, plans queries, maintains indexes and transactions, and reads and writes a subset of the SQLite 3 file format. The executable has no SQLite dependency. The test suite and benchmarks use real SQLite as an independent reference.

**Use offline copies of disposable databases.** Blood SQLite loads the database into memory and replaces the whole file on commit. It has no SQLite-compatible locking, WAL writes or crash-recovery journal. A separate [read-only WAL mode](docs/wal.md) accepts a matched pair of copied files. Keep native SQLite connections closed while Blood is working on a file.

[Benchmarks and raw samples](bench/results/README.md) · [SQL reference](docs/grammar.md) · [Storage compatibility](docs/file-format.md) · [Architecture and API](docs/architecture.md)

GitHub's language chart currently omits `.blood` files. The [CLI](main.blood), [parser](syntax.blood), [query engine](engine/) and [SQLite file codec](storage/) are written in Blood. Python runs the comparison and interoperability tests. The only C source is the [timer for native SQLite](bench/sqlite_timer.c).

## Benchmarks against native SQLite

At **100,000 events**, upstream **SQLite 3.55.0** had a lower median in **15 of 18 in-memory workloads** and **18 of 21 CLI workloads** on an Apple M4 Pro. Blood was faster on grouped counts and sums, filtered grouping and top-32 sorting in memory. SQLite led on writes, joins, window ranking, date bucketing and JSON extraction.

The same Blood executable ran **157 cases per SQLite build** across four dataset sizes. Each time is a **median per batch** over ten alternating pairs after two warm-up pairs. The reports include the median absolute deviation, every sample and the SQL and result digests.

| Native SQLite build | All timings | Raw samples | In-memory chart |
| --- | --- | --- | --- |
| [Upstream 3.55.0](https://www.sqlite.org/releaselog/3_55_0.html) | [157 cases](bench/results/upstream-m4-pro.md) | [JSON](bench/results/upstream-m4-pro.json) | [SVG](bench/results/upstream-m4-pro.svg) |
| Apple 3.51.0 | [157 cases](bench/results/apple-m4-pro.md) | [JSON](bench/results/apple-m4-pro.json) | [SVG](bench/results/apple-m4-pro.svg) |
| Homebrew 3.53.4 | [157 cases](bench/results/homebrew-m4-pro.md) | [JSON](bench/results/homebrew-m4-pro.json) | [SVG](bench/results/homebrew-m4-pro.svg) |

![All 18 in-memory workloads on 100,000 events against SQLite 3.55.0. Blood had lower median times for grouped and filtered aggregation and bounded sorting.](bench/results/upstream-m4-pro.svg)

### What changes with file access

Blood took **13.09 ms** for eight in-memory top-32 sorts against **17.01 ms** for upstream SQLite. In the file-based CLI the order reversed. The CLI clock includes process startup, loading the file, SQL execution, output and exit. The in-memory clock includes SQL parsing, execution and result formatting after loading the data.

| Selected file batches at 100,000 events | SQLite 3.55.0 | Blood SQLite |
| --- | ---: | ---: |
| 200 key hits and 200 misses | 5.158 ms | 3.621 ms |
| 32 secondary-index lookups | 17.245 ms | 13.526 ms |
| 8 grouped sums and counts | 101.068 ms | 58.593 ms |
| 8 top-32 sorts | 21.488 ms | 31.715 ms |
| 12 text filters | 42.714 ms | 111.016 ms |
| Create, populate and index | 57.335 ms | 91.734 ms |
| 4 small write transactions | 4.727 ms | 77.062 ms |

**The engines have different locking and recovery guarantees.** Blood replaces the whole file on each dirty commit. The harness checks outputs, reopens written files in native SQLite, runs `PRAGMA integrity_check` and compares ordered rows. The timed workloads agree on results. The wider SQL suite documents a [filtered window difference with SQLite 3.55.0](docs/windows.md#a-difference-in-sqlite-3550).

See [results by dataset size and reproduction steps](bench/results/README.md), [workload definitions](bench/README.md) and the [exact measured revision](https://github.com/AakarSharma/blood-sqlite/commit/fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a).

## Build and run

The package pins Blood 0.0.28. The bootstrap script downloads a checksum-verified compiler into `.local/toolchain` without changing the system installation.

```sh
git clone https://github.com/AakarSharma/blood-sqlite.git
cd blood-sqlite
make bootstrap
make
./build/blood-sqlite --header :memory: < examples/sales.sql
```

The [example](examples/sales.sql) creates two STRICT tables, combines repeated sales with an UPSERT and uses a LEFT JOIN to include unsold items.

```text
name|sold|revenue_cents
Tea|5|1250
Coffee|2|800
Cocoa|0|0
```

The bootstrap supports Apple Silicon on macOS 15+ with recent Xcode Command Line Tools, and Linux x86-64 or arm64 with glibc 2.27+ and Clang 16+. See the [Blood platform requirements](https://github.com/anomalyco/blood/tree/v0.0.28#get-started) for CPU details. With a compatible compiler already on PATH you can skip bootstrap. Set `BLOOD` to select a different compiler executable.

### Explore from a terminal

Run `./build/blood-sqlite` to open an in-memory shell. SQL can span lines. End a command with a semicolon. Commands that start with a dot take a line of their own.

```text
.headers on
CREATE TABLE items(name TEXT, qty INT);
INSERT INTO items VALUES ('tea', 3), ('coffee', 2);
.tables
.schema items
SELECT name, qty FROM items ORDER BY qty DESC;
.quit
```

Use `.help` for output settings and catalog commands. A failed SQL statement prints an error and leaves the session available. Leaving the shell discards any open transaction. A writable file session holds the Blood writer lock until exit. Keep SQLite and other applications away from that copy. Piped SQL runs in batch mode unless `--interactive` is set. Use `--batch` to suppress automatic shell entry on a terminal.

### Try a file round trip

Use a fresh temporary directory so the demo cannot change an existing database.

```sh
dir=$(mktemp -d)
./build/blood-sqlite "$dir/sales.db" < examples/sales.sql
sqlite3 "$dir/sales.db" 'PRAGMA integrity_check; SELECT sum(units) FROM sales;'
sqlite3 "$dir/sales.db" 'UPDATE sales SET units=6 WHERE item_id=1;'
./build/blood-sqlite --readonly "$dir/sales.db" 'SELECT sum(units) FROM sales;'
```

SQLite should print `ok` and `7`. Blood should then read the updated total of `8`. Pass SQL as the second argument or pipe a script to stdin. The default database is `:memory:`. Use `--header`, `--separator TEXT` and `--nullvalue TEXT` to control text output. The [Blood API example](examples/embedding.blood) shows typed parameters and in-memory snapshots.

## Compatibility

| Area | Implemented |
| --- | --- |
| Queries | Filters, inner and left joins with ON, USING or NATURAL, [window functions and filtered aggregates](docs/windows.md), grouping, DISTINCT, sorting, limits, set operations, uncorrelated subqueries and bounded recursive CTEs |
| Functions | [JSON text and path operators](docs/json.md), [date and time with explicit inputs](docs/datetime.md), numeric, text and binary functions |
| Schema and writes | Rowid tables, [stored views](docs/grammar.md#stored-views), CREATE TABLE AS, ADD COLUMN, primary and secondary indexes, UNIQUE, NOT NULL, CHECK, STRICT, [immediate foreign keys](docs/foreign-keys.md), defaults, AUTOINCREMENT, INSERT, UPDATE, DELETE, UPSERT and RETURNING |
| Transactions | Statement rollback, BEGIN, COMMIT, ROLLBACK, nested savepoints and transactional schema changes |
| Files | UTF-8 SQLite 3 rowid tables, B-trees, overflow pages, 512–65,536 byte pages, supported indexes and metadata |

This is a partial reimplementation. Foreign-key checks default to off on each connection. It lacks triggers, cascading or deferred foreign keys, virtual tables, WITHOUT ROWID, correlated subqueries and the SQLite C API. The CLI file limit is 1 GiB. Every file and decoded result must fit in memory. Some supported inputs are read-only. Check the [SQL limits](docs/grammar.md) and [file restrictions](docs/file-format.md) before use.

## Test and benchmark locally

Install Python 3.8+, the SQLite CLI (3.45+ for the full test suite), a C compiler and SQLite development headers. Python uses only the standard library.

```sh
make test
make sanitize
make bench-quick
python3 bench/verify.py bench/results/apple-m4-pro.json --live
```

`make test` runs Blood's checker, linter and release tests plus the CLI, interoperability, transaction and differential suites. `make sanitize` runs native tests under AddressSanitizer and UndefinedBehaviorSanitizer. The [benchmark guide](bench/README.md) explains the workloads, timing boundaries and result validation.
