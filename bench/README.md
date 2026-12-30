# Blood SQLite benchmarks

The [published results](results/README.md) cover 157 cases per SQLite build through 100,000 events. The default local suite compares the Blood CLI with SQLite across deterministic workloads at 1,000, 5,000 and 20,000 events. It reports CLI wall time and steady-state SQL time in separate tables. Each comparison runs the same SQL and verifies the results against SQLite before recording timings.

## Run

Build `build/blood-sqlite` and make `sqlite3` available on `PATH`. The runner uses Python 3.8 or later and its standard library. The steady-state section compiles [a small SQLite C adapter](sqlite_timer.c) with `cc -O2` and links the installed SQLite development library.

```sh
python3 bench/run.py --json benchmark.json > benchmark.md
```

The default run records six measured pairs after two warm-up pairs per case. Use `--quick` for 128 and 1,024 events with four measured pairs and one warm-up pair. `--rows`, `--runs`, `--warmups` and `--timeout` override their respective defaults. Use `--candidate` or `--reference` to select another executable. Use `--cli-only` to skip the C adapter or `--sqlite-timer` to supply an adapter built against a specific SQLite library. Pass `--blood-compiler` with the compiler that built the candidate to record its version and build revision.

Workload version 2 is the default. It runs 21 CLI cases and 18 in-memory cases per dataset size, plus a single CLI startup case. Pass `--workload-version 1` to repeat the earlier workload set.

The Markdown table goes to stdout and progress goes to stderr. `--json` writes the raw data to a new file after all checks and measured runs pass. The runner generates temporary databases and fixtures locally and removes them on exit.

## Build a pinned SQLite reference

To compare against an upstream release independently of installed SQLite libraries, run the following commands after building Blood.

```sh
make sqlite-reference
ref=build/sqlite-3.55.0
python3 bench/run.py --reference "$ref/sqlite3" --sqlite-timer "$ref/sqlite_timer" \
  --rows 1000 5000 20000 100000 --runs 10 --warmups 2 \
  --blood-compiler .local/toolchain/blood --json build/upstream.json > build/upstream.md
python3 bench/verify.py build/upstream.json --live --reference "$ref/sqlite3" --exact-fixtures
```

[The build script](../scripts/build_sqlite.py) verifies the published SHA3-256 of the [SQLite amalgamation](https://www.sqlite.org/download.html) before compiling anything. The CLI and timing adapter link the same local SQLite object file. The shell and SQLite core use `-O3 -DNDEBUG`. Only the timer code uses `-O2`. Set `CC` to choose the C compiler. The downloaded C source is used only for the reference build. It does not enter the Blood executable.

## Timed scopes

**CLI wall time** starts immediately before the runner launches each process and ends after it captures output and the process exits. It includes startup, SQL input, file opening, database work and output through the pipes. The constant query provides a startup baseline. A separate file reopen with one key hit shows the cost of opening a populated file for a single query. Repeated file queries run in one open connection. Fixture creation, copies, database verification and result comparison run outside the clock.

**Steady-state SQL time** uses one native process and one `:memory:` database per sample. Each engine loads the same setup SQL first. The in-process clock covers parsing the timed SQL, executing it and assembling pipe-delimited result text. The engine flushes that text to stdout after the clock stops. Process launch, setup, loading the timed input and flushing stdout run outside this clock. The SQLite adapter uses `sqlite3_exec` and buffers its callback output. Blood uses `--bench SETUP.sql :memory:`. The SQLite CLI and the linked SQLite library can come from different builds. The JSON records their versions and source IDs separately.

Both engines parse every timed statement. Neither reuses a prepared statement from a previous sample. Blood expands a column-based bulk import to its ordinary reusable in-memory catalog before the setup phase returns. The timed writes include the SQL probes listed below. Only the CLI scope measures complete imports.

## Workloads

| Case | Work per sample | Scope |
| --- | --- | --- |
| Startup and constant query | Open `:memory:` and run `SELECT 1`. | CLI |
| Memory bulk insert | Create two tables in memory, insert all rows in one transaction, build the secondary index and query summary totals. | CLI |
| File bulk create | Create a database file with the same tables, rows and index in one transaction. | CLI |
| Bulk append | Add 256 rows to an existing indexed table in one transaction. | Both |
| Small commits | Run four transactions with one update, delete and insert in each. | Both |
| Indexed update commit | Change the secondary index key for up to 256 rows in the middle of the primary key range and commit once. | Both |
| Range delete commit | Delete up to 256 rows from the same primary key range and commit once. | Both |
| Update and delete rollback | Update and delete disjoint ranges, check the affected rows, roll back and check them again. | Both |
| Key hits and misses | Run 200 primary key hits interleaved with 200 misses. | Both |
| Secondary index | Run 32 equality lookups against a secondary index and return values from the table. | Both |
| Primary key ranges | Run 24 ordered ranges of up to 128 rows each. | Both |
| Aggregate | Run eight full-table queries for count, sum, minimum and maximum. | Both |
| Numeric filter | Run 12 queries with an unindexed integer predicate and aggregate the matches. | Both |
| Text filter | Run six `LIKE` and six `SUBSTR` predicates with `LENGTH` in the result. | Both |
| Group by | Run eight count and sum queries grouped by team. | Both |
| Inner join | Run 16 primary key ranges of up to 128 rows and join each event to its team. | Both |
| Sort with limit | Run eight unindexed descending sorts limited to 32 rows, with primary key tie-breaking. | Both |
| Top 3 per team | Rank all events by descending score within each team, breaking ties by primary key, and return up to three per team. | Both, version 2 |
| Filtered aggregate | Run two grouped counts and sums over active events using `FILTER`. | Both, version 2 |
| Date bucketing | Group events by UTC date with timestamps spaced 15 minutes apart from 2024-01-01. Return each day's count and sum. | Both, version 2 |
| JSON extraction | Construct a nested JSON document per event, extract its numeric score and sum the extracted scores. | Both, version 2 |
| File reopen and key hit | Open a populated database file and return the last event by primary key. | CLI |

The workload data uses deterministic integer and text values with 32 teams and 128 secondary-index buckets. Probe keys and ranges come from a fixed seed. Result order is explicit wherever a query returns multiple rows. Every file-based sample has a fresh copy of the SQLite-built fixture or starts from a new database file. File reads use the operating system's normal cache. The copies can be warm from filesystem activity during setup, so these measurements represent ordinary file opening and use on the benchmark machine.

The JSON case constructs its document from SQL string literals and integer columns. Blood can [recognize this expression](../docs/json.md) and read the requested value directly after checking the template and substitution types. This case tells us little about parsing arbitrary documents stored in a text column.

## Correctness and reporting

SQLite runs each case before timing to establish the expected stdout bytes. The steady-state reference adapter also checks its result against the ordinary SQLite CLI. The runner compares each candidate preflight, warm-up and measured result using the same expected output. File writes are reopened by both engines during candidate validation, with full ordered table state and SQLite `PRAGMA integrity_check` checked outside the clock. The runner hashes read fixtures after execution to detect changes. In-memory write preflights verify full ordered state. Measured steady-state writes use small indexed probes against the changed rows. The separate memory bulk-load case includes a summary query over the newly loaded table.

The runner alternates engine order within each case and flips the starting engine across adjacent cases. The table shows the median elapsed milliseconds and median absolute deviation, with warm-up samples excluded. The ratio divides the SQLite median by the Blood median, so values above 1 favor Blood. Compare timings within the same scope. A ratio close to 1 and a large spread warrant reading the raw samples before drawing a conclusion.

Use the raw JSON with the Markdown table when reporting results. JSON records all pairs in order, both engines' elapsed nanoseconds, medians, deviations, minima and maxima, executable hashes, SQLite build information, fixture settings, and digests for the SQL and checked output. It records the Git revision, worktree status and available compiler information without machine names, executable paths or usernames. The fixture's journal mode and synchronous settings describe the SQLite file baseline. Blood uses a whole-file write and rename on commit, so report persistence performance alongside the commit semantics for each engine.

## Verify a report

```sh
python3 bench/verify.py benchmark.json
python3 bench/verify.py benchmark.json --live
```

The verifier checks format v2 reports against the workload version recorded in their configuration. Reports without a workload version use the original workload set. It checks the payload checksum, workload SQL digests, case and operation counts, pair order, duration samples, timing summaries and median ratios. `--live` recreates the databases and replays the SQL with native SQLite to verify recorded stdout and ordered database state. Live verification can use `--reference` to select a SQLite executable. Add `--exact-fixtures` to check fixture bytes and file settings with the original SQLite build. The verifier takes no new benchmark timings.

Pass `--sha256` with the full file digest from a trusted copy to check the report byte for byte. The embedded checksum catches changes to the payload and the live replay checks recorded SQLite results. Historical elapsed times come from the report's raw samples.

## Validate the harness

```sh
python3 bench/run.py --self-test --quick
python3 -m unittest discover -s bench -v
```

Self-test mode runs SQLite against SQLite and clearly labels the report. It exercises both timing paths and verifies the fixture and output checks using native SQLite. It is for harness validation. Use a comparison with the built Blood CLI to measure Blood.

## Generate a comparison chart

```sh
python3 bench/plot.py benchmark.json > memory.svg
```

The plotter verifies the report and renders all in-memory workloads at the largest row count. Pass `--rows 20000` to select another measured size. Bar lengths use the base-2 logarithm of the ratio, so halving or doubling the time produces equal lengths on opposite sides of the center line. The two time columns give the original batch medians in milliseconds.

## Comparing revisions

The published [revision comparison](results/progress.md) uses the upstream SQLite reference. With both commits available locally, regenerate it from the repository root.

```sh
git show 36a05a22bebf65d389f21db69df99c2aec6f3b29:bench/results/upstream-m4-pro.json > build/v02.json
python3 bench/compare.py build/v02.json bench/results/upstream-m4-pro.json > build/progress.md
diff -u bench/results/progress.md build/progress.md
git show c345393cc80eb8aed0829006d4041df0d9bc0d4b:bench/results/upstream-m4-pro.json > build/v030.json
python3 bench/compare.py build/v030.json bench/results/upstream-m4-pro.json > build/from-v030.md
diff -u bench/results/progress-from-v030.md build/from-v030.md
git show 3b7ecb997e9d8f3831a9857fc19363c029cb16df:bench/results/upstream-m4-pro.json > build/v031.json
python3 bench/compare.py build/v031.json bench/results/upstream-m4-pro.json > build/from-v031.md
diff -u bench/results/progress-from-v031.md build/from-v031.md
```

The script verifies both reports and requires clean Git revisions, matching Blood compiler metadata, SQLite binaries, environment, fixtures, SQL and checked results. Old and new runs were performed separately. The table includes both SQLite medians and the number of measured pairs favoring Blood in the new run. To compare the installed SQLite builds, substitute `apple` or `homebrew` for `upstream` in the first two commands. Their tables are [Apple](results/progress-apple.md) and [Homebrew](results/progress-homebrew.md).

## Separate macOS measurements

Run these commands from a clean checkout after `make` and `make sqlite-reference`. Use fresh JSON paths for each run.

```sh
ref=build/sqlite-3.55.0
for mode in fullfsync fsync; do
  python3 bench/fullsync.py --suite --mode "$mode" \
    --reference "$ref/sqlite3" --sqlite-timer "$ref/sqlite_timer" \
    --blood-compiler .local/toolchain/blood \
    --rows 1000 5000 20000 100000 --runs 10 --warmups 2 \
    --json "build/$mode.json" > "build/$mode.md"
done
python3 bench/footprint.py --reference "$ref/sqlite3" --rows 100000 --runs 6 \
  --json build/footprint.json > build/footprint.md
python3 bench/file_replace.py --json build/replacement.json > build/replacement.md
```

Each flush experiment repeats the complete suite with fresh timings. The [full-flush experiment](results/diagnostics/fullsync-m4-pro.md) adds `-cmd 'PRAGMA fullfsync=ON;'` to each file-backed SQLite invocation, including reads. The CLI clock includes that startup work. The [ordinary fsync experiment](results/diagnostics/fsync-m4-pro.md) passes `--sync fsync` only to file-backed Blood invocations. The commands for in-memory databases stay unchanged. See [flush policy](../docs/file-format.md#flush-policy) for how the two commit protocols differ. Equal flush requests do not establish equal crash safety.

The runner checks the effective SQLite pragma on a separate database before timing. The outer JSON records the exact file arguments. Its `benchmark` field contains the same verified format as a default run. To replay the SQL and state checks for a published experiment, extract that field and use the ordinary verifier.

```sh
for mode in fullsync fsync; do
  python3 -c 'import json,sys; json.dump(json.load(sys.stdin)["benchmark"],sys.stdout)' \
    < "bench/results/diagnostics/$mode-m4-pro.json" > "build/$mode-replay.json"
  python3 bench/verify.py "build/$mode-replay.json" --live --exact-fixtures \
    --reference build/sqlite-3.55.0/sqlite3
done
```

For a shorter run of just the file modifications and rollback controls, omit `--suite`, `--sqlite-timer` and `--blood-compiler`. That mode uses the original file-only report format.

The [file replacement control](results/diagnostics/replacement-m4-pro.md) times the filesystem steps without either database engine. It writes a 4 KiB or 4 MiB temporary sibling file, syncs it, replaces the target and syncs the directory. Each pair uses the same random bytes with `fsync` and `F_FULLFSYNC` in alternating order. It checks the full contents after each replacement and stops on any failed flush. The [raw samples](results/diagnostics/replacement-m4-pro.json) include all four warm-up pairs and 24 timed pairs per size. These operations occur in the system temporary directory. Use a local volume that supports both requests.

The [memory experiment](results/diagnostics/footprint-m4-pro.md) measures peak resident bytes for each CLI process via macOS `/usr/bin/time -l`. It repeats all 22 CLI workloads at a single size, including startup. Only the original process is metered. Preflight and file verification run separately. These samples and both flush experiments stay out of the main timing counts.

The published memory run included a third executable, the exact earlier Blood binary. The six repetitions use all six orders once per workload. To include that build, add `--previous PATH_TO_EARLIER_BINARY --previous-report build/v02.json` to the memory command above. The binary hash must match the verified earlier report. A local build on a different machine may produce a different hash. Without these options the script alternates just SQLite and the local Blood build.

`bench/verify.py` handles the primary latency reports. The supplemental SQL experiments reuse the same preflight and validation code. Run `python3 -m unittest discover -s bench` to verify the committed samples, recompute the tables and compare the workload and executable digests.
