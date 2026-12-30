# Benchmarks on the Apple M4 Pro

One Blood SQLite 0.2.0 binary ran **157 cases against each of three native SQLite builds**. All three comparisons used identical SQL, input rows and parameters. The checked query outputs and final database contents matched across builds. Each run has its own timings for both engines.

| SQLite reference | All 157 cases | Paired samples | 100,000-event in-memory chart |
| --- | --- | --- | --- |
| Upstream 3.55.0 | [Table](upstream-m4-pro.md) | [JSON](upstream-m4-pro.json) | [Chart](upstream-m4-pro.svg) |
| Apple 3.51.0 | [Table](apple-m4-pro.md) | [JSON](apple-m4-pro.json) | [Chart](apple-m4-pro.svg) |
| Homebrew 3.53.4 | [Table](homebrew-m4-pro.md) | [JSON](homebrew-m4-pro.json) | [Chart](homebrew-m4-pro.svg) |

[Workload definitions](../README.md) · [Harness](../run.py) · [Verifier](../verify.py) · [Measured code](https://github.com/AakarSharma/blood-sqlite/tree/fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a)

## How results changed with size

Each cell counts workloads where **Blood had the lower median**. This includes small differences within the observed spread. The startup baseline has no event count and is excluded. Workloads contain different amounts of work, so these counts cannot establish an overall speed ratio.

| Events | CLI vs upstream | CLI vs Apple | CLI vs Homebrew | In memory vs upstream | In memory vs Apple | In memory vs Homebrew |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 14 of 21 | 16 of 21 | 16 of 21 | 10 of 18 | 8 of 18 | 11 of 18 |
| 5,000 | 6 of 21 | 12 of 21 | 9 of 21 | 8 of 18 | 7 of 18 | 10 of 18 |
| 20,000 | 5 of 21 | 8 of 21 | 7 of 21 | 6 of 18 | 6 of 18 | 7 of 18 |
| 100,000 | 3 of 21 | 6 of 21 | 6 of 21 | 3 of 18 | 4 of 18 | 3 of 18 |

At 100,000 events, three in-memory batches favored Blood in all runs. They were the eight grouped sums and counts, the two filtered grouping queries and the eight top-32 sorts. The 400 primary-key probes also favored Blood by a small margin against Apple SQLite. SQLite had a lower median on the other 14 in-memory workloads across all three runs.

In the CLI, Blood led on primary-key probes, secondary-index lookups and grouped sums in all three runs at 100,000 events. SQLite led on all file writes. For four small transactions, Blood took 77–80 ms and SQLite took 4.7–5.8 ms per batch.

The runs took place separately. Compiler options, system load and file layout can affect the results along with SQLite version. Even the same Blood executable has different timings across runs. Compare each engine with the reference from its own run.

## What was measured

The [measured revision](https://github.com/AakarSharma/blood-sqlite/commit/fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a) was built from a clean checkout on December 30, 2026. The data is synthetic. The results describe this machine, these builds and these SQL batches.

| Component | Configuration |
| --- | --- |
| Machine | Apple M4 Pro, 14 logical CPUs, 48 GiB unified memory |
| Host | macOS 26.5.2, arm64 |
| Blood | 0.0.28, compiler `43475fb3`, release build with `--opt 3` |
| Upstream reference | [SQLite 3.55.0](https://www.sqlite.org/releaselog/3_55_0.html), compiled from checksum-verified sources with Apple Clang 21.0.0 and `-O3 -DNDEBUG`. The CLI and timer link the same SQLite object file. |
| Installed references | Apple SQLite 3.51.0 and Homebrew SQLite 3.53.4, each paired with its own library. The CLI and timer reported matching SQLite source IDs within all three runs. |
| SQLite file settings | 4,096-byte pages, DELETE journal mode, synchronous 2 (FULL) |
| Timing adapter | Apple Clang 21.0.0, C11, `-O2` |
| Runner | Python 3.8.18, standard library |
| Data | 32 teams and 1,000 / 5,000 / 20,000 / 100,000 events, 128 index buckets |
| Samples | Two warm-up pairs and ten measured pairs per case. The engine running first alternates. |

Each size has 21 CLI workloads and 18 in-memory workloads. Four sizes plus one startup measurement give **157 cases per build**. Across the three builds the runner recorded **4,710 measured pairs** and **942 warm-up pairs**. The tables report the median and the median absolute deviation of ten elapsed times for each engine. The ratio is SQLite median time divided by Blood median time. Ratios above 1 favor Blood. A workload can include many statements. For example, one key-lookup batch contains 200 hits and 200 misses.

**CLI wall time** includes startup, opening a file or in-memory database, SQL input, execution, output and process exit. File fixtures are copied for each run and use the operating system's normal cache. This is a warm-cache-friendly setup. Reopening a small database can be dominated by startup.

**In-memory SQL time** starts after both processes have separately loaded the same data. It includes parsing, query execution and formatting the result, with stdout flushing and database destruction outside the timing interval. Write batches include small validation queries. Each engine runs a new process for the next sample. See [the complete measurement protocol](../README.md).

## Interpreting the results

Blood stores rows and index entries in sorted arrays in memory. It can binary search a rowid or secondary key and use hash aggregation for grouped queries. It can also keep the best rows for small sorted limits. Updates to sorted arrays can move many entries. In file mode even a narrow read loads the main file bytes, though bounded reads can skip decoding most records.

SQLite and Blood make **different durability guarantees**. SQLite manages its pager and rollback journal. Blood creates an in-memory image and replaces the entire file on commit. An in-memory commit does not measure storage durability. A file commit includes the cost of each engine's own persistence strategy. Blood should only be used on disposable offline copies.

These are workload-specific observations. The harness checks output equality before collecting samples, checks every measured response, and validates file writes by reopening the database in native SQLite. This suite does not measure concurrency, power loss, memory usage, network filesystems or performance with prepared statements reused across separate executions. A small difference within the reported spread is weak evidence of a lead.

## Reproduce or audit

Run these commands in a fresh checkout of the measured revision with a C compiler, Python, SQLite and its development headers installed. The bootstrap installs Blood locally. The [reference builder](../../scripts/build_sqlite.py) downloads and verifies the SQLite amalgamation and builds a separate reference CLI and adapter. Use new output names if running again.

```sh
make bootstrap
make test
make sqlite-reference
ref=build/sqlite-3.55.0
python3 bench/run.py --reference "$ref/sqlite3" --sqlite-timer "$ref/sqlite_timer" \
  --rows 1000 5000 20000 100000 --runs 10 --warmups 2 \
  --blood-compiler .local/toolchain/blood --json build/local.json > build/local.md
python3 bench/verify.py build/local.json --live --reference "$ref/sqlite3" --exact-fixtures
python3 bench/plot.py build/local.json > build/local.svg
```

To use the system SQLite build, omit `--reference` and `--sqlite-timer` from the timing command. On the benchmark Mac the Apple run used `--reference /usr/bin/sqlite3` and the system library.

To audit the published reports on the current main branch, run the following commands.

```sh
make sqlite-reference
for name in upstream apple homebrew; do
  python3 bench/verify.py "bench/results/$name-m4-pro.json" --live \
    --reference build/sqlite-3.55.0/sqlite3
done
```

The verifier regenerates SQL, checks every paired measurement and recomputes the statistics. Live replay also compares SQLite's output and final database contents against the recorded digests. Add `--exact-fixtures` only when using the same SQLite build and settings. Other builds may generate a different file layout with the same logical data. The JSON includes executable hashes, SQLite source IDs, fixture settings and all warm-up and measured durations.

### Run against a separate SQLite installation

The Homebrew run used the CLI and library from the same installation. The CLI path controls the command-line reference. The header and library search paths control what the C adapter builds against. The raw reports record the SQLite source ID returned by each executable. Compare those IDs when testing with another installation.

```sh
prefix=$(brew --prefix sqlite)
CPATH="$prefix/include" LIBRARY_PATH="$prefix/lib" \
  python3 bench/run.py --reference "$prefix/bin/sqlite3" \
  --rows 1000 5000 20000 100000 --runs 10 --warmups 2 \
  --blood-compiler .local/toolchain/blood --json build/homebrew.json > build/homebrew.md
python3 bench/verify.py build/homebrew.json --live --reference "$prefix/bin/sqlite3"
```

The installed version may differ from the one measured here. The [report tests](../test_published.py) compare the candidate executable hash, workload SQL, input sizes, actions, expected output and final state across all three recorded runs. The tests also regenerate all three Markdown tables and charts from the paired samples.
