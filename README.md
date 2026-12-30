# Blood SQLite

[![Test](https://github.com/AakarSharma/blood-sqlite/actions/workflows/test.yml/badge.svg)](https://github.com/AakarSharma/blood-sqlite/actions/workflows/test.yml)

An experimental SQL engine written from scratch in [Blood](https://github.com/anomalyco/blood). It parses SQL, plans queries, maintains indexes and transactions, and reads and writes a subset of the SQLite 3 file format. The executable has no SQLite dependency. The test suite and benchmarks use real SQLite as an independent reference.

**Use offline copies of disposable databases.** Blood SQLite loads the database into memory and replaces the whole file on commit. It has no SQLite-compatible locking, WAL writes or crash-recovery journal. A separate [read-only WAL mode](docs/wal.md) accepts a matched pair of copied files. Keep native SQLite connections closed while Blood is working on a file.

[Benchmarks and raw samples](bench/results/README.md) · [SQL reference](docs/grammar.md) · [Storage compatibility](docs/file-format.md) · [Architecture and API](docs/architecture.md)

GitHub's language chart currently omits `.blood` files. The [CLI](main.blood), [parser](syntax.blood), [query engine](engine/) and [SQLite file codec](storage/) are written in Blood. Python runs the comparison and interoperability tests. The only C source is the [timer for native SQLite](bench/sqlite_timer.c).

## Benchmarks against native SQLite

The same Blood executable ran **125 cases against each of two SQLite builds** on an Apple M4 Pro. At 100,000 events, Blood had a lower median on **3 of 14 in-memory workloads** in both runs. Grouped aggregation and bounded sorting showed the clearest gains. Primary-key probes were close against Homebrew. SQLite was faster on the other 11 workloads, including joins, filters, indexed updates and rollback.

| Reference | All timings | Raw samples | In-memory chart |
| --- | --- | --- | --- |
| Apple SQLite 3.51.0 | [125 cases](bench/results/apple-m4-pro.md) | [JSON](bench/results/apple-m4-pro.json) | [SVG](bench/results/apple-m4-pro.svg) |
| Homebrew SQLite 3.53.4 | [125 cases](bench/results/homebrew-m4-pro.md) | [JSON](bench/results/homebrew-m4-pro.json) | [SVG](bench/results/homebrew-m4-pro.svg) |

![Median times for all 14 in-memory workloads at 100,000 events against Apple SQLite. Blood leads on bounded sorting, grouping and primary-key probes.](bench/results/apple-m4-pro.svg)

### What changes with file access

Eight top-32 sorts took 10.36 ms in Blood and 17.75 ms in Apple SQLite in memory. With the file-based CLI, SQLite finished the same batch sooner. Blood reads the file into memory and rewrites the entire image on a dirty commit. **The engines have different locking and recovery guarantees.**

| Selected file batches at 100,000 events | Apple 3.51.0 | Blood, first run | Homebrew 3.53.4 | Blood, second run |
| --- | ---: | ---: | ---: | ---: |
| 200 key hits and 200 misses | 5.897 ms | 3.340 ms | 5.587 ms | 3.472 ms |
| 8 grouped sums and counts | 92.379 ms | 77.269 ms | 110.893 ms | 82.620 ms |
| 8 top-32 sorts | 22.915 ms | 35.311 ms | 26.569 ms | 38.748 ms |
| 12 text filters | 47.490 ms | 115.398 ms | 50.060 ms | 127.069 ms |
| Create, populate and index | 65.651 ms | 91.024 ms | 74.074 ms | 102.408 ms |
| 4 small write transactions | 5.536 ms | 92.643 ms | 6.457 ms | 103.587 ms |

Each time is a **median per batch**. In-memory timings include SQL parsing, execution and result formatting. CLI timings also include startup, file I/O, output and exit. Each case had two warm-up pairs and ten measured pairs in alternating order. The two runs used the same SQL and matched native SQLite's outputs and final database states.

See [results by dataset size and reproduction steps](bench/results/README.md), [workload definitions](bench/README.md) and the [exact source revision](https://github.com/AakarSharma/blood-sqlite/commit/1a2363ad1717fa1786b4d09cce587f53f2e02e3d). The reports include median absolute deviations at 1,000, 5,000, 20,000 and 100,000 events.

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
| Schema and writes | Rowid tables, CREATE TABLE AS, ADD COLUMN, primary and secondary indexes, UNIQUE, NOT NULL, CHECK, STRICT, [immediate foreign keys](docs/foreign-keys.md), defaults, AUTOINCREMENT, INSERT, UPDATE, DELETE, UPSERT and RETURNING |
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
