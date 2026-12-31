# Blood SQLite

[![Test](https://github.com/AakarSharma/blood-sqlite/actions/workflows/test.yml/badge.svg)](https://github.com/AakarSharma/blood-sqlite/actions/workflows/test.yml)

An experimental SQL engine written from scratch in [Blood](https://github.com/anomalyco/blood). It parses SQL, plans queries, maintains indexes and transactions, and reads and writes a subset of the SQLite 3 file format. The executable has no SQLite dependency. The test suite and benchmarks use real SQLite as an independent reference.

**Use a disposable offline copy in a private directory.** Close all other connections first. The [file guide](docs/file-format.md) covers supported files, [recovery after an interruption](docs/file-format.md#after-an-interruption) and how writes reach disk. The default requests ordinary `fsync`. Power loss can undo a recent acknowledged commit. On macOS, `--sync full` requests hardware flushes with a fallback to `fsync`.

[Benchmark report](bench/results/README.md) · [Disk tests](bench/results/commits-m4-pro.md) · [SQL reference](docs/grammar.md) · [Architecture and API](docs/architecture.md) · [WAL snapshots](docs/wal.md)

The [CLI](main.blood), [parser](syntax.blood), [engine](engine/) and [file codec](storage/) are written in Blood. Python runs the comparison and interoperability tests. The one C file is the [timer for native SQLite](bench/sqlite_timer.c).

## Benchmarks against native SQLite

On an Apple M4 Pro, Blood SQLite 0.4.0 had lower median times in **154 of 157 cases** against SQLite 3.55.0, including **17 of 20 disk writes**. In the [separate disk suite](bench/results/commits-m4-pro.md), Blood had a lower median in 15 of 30 cases. Each row below compares the same executable to a different SQLite build. Each case has 20 measured pairs after four warm-ups. A close median can change between runs.

| SQLite build | In memory | CLI | Total | Disk writes within CLI | Results |
| --- | ---: | ---: | ---: | ---: | --- |
| Upstream 3.55.0 | 72/72 | 82/85 | 154/157 | 17/20 | [Table](bench/results/upstream-m4-pro.md) · [Samples](bench/results/upstream-m4-pro.json) · [Chart](bench/results/upstream-m4-pro.svg) |
| Apple 3.51.0 | 72/72 | 85/85 | 157/157 | 20/20 | [Table](bench/results/apple-m4-pro.md) · [Samples](bench/results/apple-m4-pro.json) · [Chart](bench/results/apple-m4-pro.svg) |
| Homebrew 3.53.4 | 72/72 | 82/85 | 154/157 | 17/20 | [Table](bench/results/homebrew-m4-pro.md) · [Samples](bench/results/homebrew-m4-pro.json) · [Chart](bench/results/homebrew-m4-pro.svg) |

### What happens when each update commits separately?

In one test, the [dedicated disk suite](bench/results/commits-m4-pro.md) changes the same 32 rows in two ways. In one script each update commits immediately. The other wraps all 32 in a transaction. Each script runs in its own CLI process on a fresh 12,288-row database. The harness repeats the test with a secondary index and checks that the file change counter advances by 32 or 1 as expected.

The table shows median milliseconds for the **whole script** and the 95% interval for the ratio. A ratio above 1 means SQLite took longer.

| Disk workload | SQLite 3.55.0 | Blood SQLite 0.4.0 | Ratio | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| 32 commits, no secondary index | 11.145 | 8.160 | 1.37× | 1.294 to 1.406 |
| Same updates, one commit | 4.266 | 4.484 | 0.95× | 0.900 to 1.012 |
| 32 commits, with a secondary index | 12.980 | 10.569 | 1.23× | 1.146 to 1.288 |
| Same indexed updates, one commit | 4.524 | 4.486 | 1.01× | 0.979 to 1.101 |
| Create and index 12,288 rows | 10.134 | 7.662 | 1.32× | 1.256 to 1.375 |
| Change one row in a 180,000-row file | 4.463 | 6.027 | 0.74× | 0.692 to 0.769 |

Blood had the lower median in **15 of 30** separate disk workloads. The intervals favored Blood in 7 and SQLite in 4, with 19 including parity. Each workload had 40 measured pairs. [See all 30 intervals](bench/results/commits-m4-pro.svg) and [raw observations](bench/results/commits-m4-pro.json).

Eligible small writes change just the affected B-tree pages. A [rollback journal](docs/file-format.md#small-changes-to-an-existing-file) lets the process reuse open files across transactions while syncing each commit separately. Blood still checks the complete input before making a change. That cost shows up when a large database needs just one edit. Native SQLite can recover a hot journal after interruption. Blood cannot recover one on its own.

### At 100,000 events

Median milliseconds per batch from the [main comparison](bench/results/upstream-m4-pro.md). File timings include process startup. In-memory measurements start after loading the data.

| Workload | SQLite 3.55.0 | Blood SQLite 0.4.0 | Ratio |
| --- | ---: | ---: | ---: |
| Create, load and index a database | 60.676 | 32.450 | 1.87× |
| Append 256 rows in one transaction | 7.780 | 6.012 | 1.29× |
| Four transactions, each updating, deleting and inserting one row | 5.020 | 5.644 | 0.89× |
| Update 256 indexed values | 5.373 | 5.888 | 0.91× |
| Delete 256 consecutive rows | 5.181 | 5.752 | 0.90× |
| Group counts and sums from a file | 103.869 | 10.612 | 9.79× |
| Top three per team in memory | 42.645 | 3.499 | 12.19× |

![Median times for 18 in-memory SQL workloads at 100,000 events](bench/results/upstream-m4-pro.svg)

The harness checks the output of every timed SQL batch. Native SQLite reopens saved files, checks integrity and compares the resulting data. This project implements a [subset of SQLite](#compatibility). The timings cover synthetic, single-process workloads on one machine. They say little about concurrent use, power failures or another application's queries.

[Reproduce the results](bench/results/README.md#reproduce-or-audit) · [Peak memory](bench/results/README.md#peak-memory) · [Measured engine](https://github.com/AakarSharma/blood-sqlite/tree/fde8ee6fae88caccc16d7bc9b26d3473ab0780c7/engine)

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
