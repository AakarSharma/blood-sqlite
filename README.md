# Blood SQLite

[![Test](https://github.com/AakarSharma/blood-sqlite/actions/workflows/test.yml/badge.svg)](https://github.com/AakarSharma/blood-sqlite/actions/workflows/test.yml)

An experimental SQL engine written from scratch in [Blood](https://github.com/anomalyco/blood). It parses SQL, plans queries, maintains indexes and transactions, and reads and writes a subset of the SQLite 3 file format. The executable has no SQLite dependency. The test suite and benchmarks use real SQLite as an independent reference.

**Use offline copies of disposable databases.** Blood SQLite can read selected pages for bounded queries and replaces the entire file on every dirty commit. It has no SQLite-compatible locking, WAL writes or crash-recovery journal. A separate [read-only WAL mode](docs/wal.md) accepts a matched pair of copied files. Keep native SQLite connections closed while Blood is working on a file.

[Benchmarks and raw samples](bench/results/README.md) · [SQL reference](docs/grammar.md) · [Storage compatibility](docs/file-format.md) · [Architecture and API](docs/architecture.md)

GitHub's language chart currently omits `.blood` files. The [CLI](main.blood), [parser](syntax.blood), [query engine](engine/) and [SQLite file codec](storage/) are written in Blood. Python runs the comparison and interoperability tests. The only C source is the [timer for native SQLite](bench/sqlite_timer.c).

## Benchmarks against native SQLite

On an Apple M4 Pro, **Blood SQLite 0.3.0 had a lower median in 137 of 157 cases** against upstream SQLite 3.55.0, up from [**56 of 157** in 0.2.0](https://github.com/AakarSharma/blood-sqlite/tree/36a05a22bebf65d389f21db69df99c2aec6f3b29/bench/results). The largest remaining gap was small commits to disk.

Each count below shows how often Blood had the lower median. In-memory times cover SQL parsing, execution and result formatting after data loading. CLI times also include process startup, opening the database, output and exit. Each case used ten alternating pairs after two warm-up pairs.

| Native SQLite build | In memory | CLI | Total | All measurements |
| --- | ---: | ---: | ---: | --- |
| [Upstream 3.55.0](https://www.sqlite.org/releaselog/3_55_0.html) | 72/72 | 65/85 | 137/157 | [Timings](bench/results/upstream-m4-pro.md) · [JSON](bench/results/upstream-m4-pro.json) · [Chart](bench/results/upstream-m4-pro.svg) |
| Apple 3.51.0 | 72/72 | 65/85 | 137/157 | [Timings](bench/results/apple-m4-pro.md) · [JSON](bench/results/apple-m4-pro.json) · [Chart](bench/results/apple-m4-pro.svg) |
| Homebrew 3.53.4 | 72/72 | 65/85 | 137/157 | [Timings](bench/results/homebrew-m4-pro.md) · [JSON](bench/results/homebrew-m4-pro.json) · [Chart](bench/results/homebrew-m4-pro.svg) |

![Median SQL times for all 18 in-memory workloads at 100,000 events against SQLite 3.55.0.](bench/results/upstream-m4-pro.svg)

### Where time went

For 100,000 events, these are median **milliseconds per batch**. The [full comparison](bench/results/progress.md) includes both SQLite runs, all dataset sizes and how many of the ten pairs favored Blood. Each version used the same compiler, SQL, fixtures and SQLite binaries.

| Workload | Blood 0.2 | SQLite 3.55.0 | Blood 0.3 |
| --- | ---: | ---: | ---: |
| 12 numeric filters in memory | 51.244 | 24.927 | 6.312 |
| Top three per team in memory | 119.915 | 41.966 | 3.391 |
| 400 primary key probes in memory | 0.503 | 0.375 | 0.360 |
| Four small transactions in memory | 0.904 | 0.063 | 0.045 |
| Eight grouped sums and counts from a file | 58.593 | 101.296 | 10.306 |
| Create, populate and index a file | 91.734 | 58.672 | 45.378 |
| Append 256 rows to a file | 36.901 | 7.136 | 17.398 |
| Four small transactions on disk | 77.062 | 5.082 | 46.372 |
| Update, delete and roll back on disk | 24.055 | 4.185 | 7.308 |

The [query engine](docs/architecture.md#reducing-work-per-row) now combines filters and aggregates in a single scan, keeps only the best rows for supported ranked queries and packs integer and text columns. The [file reader](docs/file-format.md) can fetch selected pages and the writer can reuse unchanged records. Every dirty commit still rebuilds the file.

**SQLite and Blood offer different locking and recovery guarantees.** The [file-write experiments](bench/results/README.md#commit-cost) change one flush setting at a time while the primary comparison uses each engine's defaults. Blood also used less [peak CLI memory](bench/results/README.md#peak-memory) than its previous release in 21 of 22 cases and less than SQLite in 11.

The harness verifies every measured result. It reopens written files in native SQLite, runs `PRAGMA integrity_check` and compares the ordered rows. These synthetic tests cover part of SQLite's behavior. The [window](docs/windows.md#a-difference-in-sqlite-3550) and [SQL](docs/grammar.md) references document known differences.

[Results by dataset size](bench/results/README.md) · [Reproduce the measurements](bench/results/README.md#reproduce-or-audit) · [Measured code](https://github.com/AakarSharma/blood-sqlite/commit/d6acbda205e1489e8417c089d5a8c1301fb5a38f)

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

This is a partial reimplementation. Foreign-key checks default to off on each connection. It lacks triggers, cascading or deferred foreign keys, virtual tables, WITHOUT ROWID, correlated subqueries and the SQLite C API. The CLI file limit is 1 GiB. Full loads and file replacement require enough memory for the database and working data. Some supported inputs are read-only. Check the [SQL limits](docs/grammar.md) and [file restrictions](docs/file-format.md) before use.

## Test and benchmark locally

Install Python 3.8+, the SQLite CLI (3.45+ for the full test suite), a C compiler and SQLite development headers. Python uses only the standard library.

```sh
make test
make sanitize
make bench-quick
python3 bench/verify.py bench/results/apple-m4-pro.json --live
```

`make test` runs Blood's checker, linter and release tests plus the CLI, interoperability, transaction and differential suites. `make sanitize` runs native tests under AddressSanitizer and UndefinedBehaviorSanitizer. The [benchmark guide](bench/README.md) explains the workloads, timing boundaries and result validation.
