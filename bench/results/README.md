# Benchmark on the Apple M4 Pro

[All 125 comparisons](apple-m4-pro.md) · [Raw paired samples](apple-m4-pro.json) · [In-memory chart](apple-m4-pro.svg) · [Workload definitions](../README.md)

## What was measured

The [measured revision](https://github.com/AakarSharma/blood-sqlite/commit/1a2363ad1717fa1786b4d09cce587f53f2e02e3d) was built from a clean checkout on December 30, 2026. The data is synthetic. The results describe this machine, these builds and these SQL batches.

| Component | Configuration |
| --- | --- |
| Machine | Apple M4 Pro, 14 logical CPUs, 48 GiB unified memory |
| Host | macOS 26.5.2, arm64 |
| Blood | 0.0.28, compiler `43475fb3`, release build with `--opt 3` |
| SQLite | Apple SQLite 3.51.0, system CLI and system SQLite library |
| SQLite file settings | 4,096-byte pages, DELETE journal mode, synchronous 2 (FULL) |
| Timing adapter | Apple Clang 21.0.0, C11, `-O2`, linked to `libsqlite3` |
| Runner | Python 3.8.18, standard library |
| Data | 32 teams and 1,000 / 5,000 / 20,000 / 100,000 events, 128 index buckets |
| Samples | Two warm-up pairs and ten measured pairs per case. The engine running first alternates. |

Each scale has 17 CLI workloads and 14 in-memory workloads. One additional startup measurement brings the total to 125 cases. The tables report the median and the median absolute deviation of ten elapsed times for each engine. The ratio is SQLite median time divided by Blood median time. Ratios above 1 favor Blood. A workload can include many statements. For example, one key-lookup batch contains 200 hits and 200 misses.

**CLI wall time** includes startup, opening a file or in-memory database, SQL input, execution, output and process exit. File fixtures are copied for each run and use the operating system's normal cache. This is a warm-cache-friendly setup. Reopening a small database can be dominated by startup.

**In-memory SQL time** starts after both processes have separately loaded the same data. It includes parsing, query execution and formatting the result, with stdout flushing and database destruction outside the timing interval. Write batches include small validation queries. Each engine runs a new process for the next sample. See [the complete measurement protocol](../README.md).

## Interpreting the results

Blood stores rows and index entries in sorted arrays in memory. It can binary search a rowid or secondary key and use hash aggregation for grouped queries. It can also keep the best rows for small sorted limits. Updates to sorted arrays can move many entries. In file mode even a narrow read loads the main file bytes, though bounded reads can skip decoding most records.

SQLite and Blood make **different durability guarantees**. SQLite manages its pager and rollback journal. Blood creates an in-memory image and replaces the entire file on commit. An in-memory commit does not measure storage durability. A file commit includes the cost of each engine's own persistence strategy. Blood should only be used on disposable offline copies.

These are workload-specific observations. The harness checks output equality before collecting samples, checks every measured response, and validates file writes by reopening the database in native SQLite. This suite does not measure concurrency, power loss, memory usage, network filesystems or performance with prepared statements reused across separate executions. A small difference within the reported spread is weak evidence of a lead.

## Reproduce or audit

Run these commands from a fresh checkout of the measured revision. The bootstrap installs the compiler locally. Install native SQLite, its development headers and a C compiler first. Use a new output name for each run so that existing samples cannot be overwritten.

```sh
make bootstrap
make test
python3 bench/run.py --rows 1000 5000 20000 100000 --runs 10 --warmups 2 \
  --blood-compiler .local/toolchain/blood --json build/local.json > build/local.md
python3 bench/verify.py build/local.json --live
python3 bench/plot.py build/local.json > build/local.svg
```

To audit the published report, run the following on the current main branch.

```sh
python3 bench/verify.py bench/results/apple-m4-pro.json --live
```

The verifier regenerates SQL, checks every paired measurement and recomputes the statistics. Live replay also compares SQLite's output and final database contents against the recorded digests. Add `--exact-fixtures` only when using the same SQLite build and settings. Other builds may generate a different file layout with the same logical data. The JSON includes the precise compiler, executable hashes, SQLite source IDs, fixture settings and raw warm-up and measured durations.
