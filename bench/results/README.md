# Benchmark on the Apple M4 Pro

The same native Blood executable ran the same 125 benchmark cases against two builds of SQLite. Each run has its own timings for both engines. The SQL, input rows, expected results and final database contents matched across builds.

| SQLite reference | All 125 cases | Paired samples | 100,000-event in-memory chart |
| --- | --- | --- | --- |
| Apple 3.51.0 | [Table](apple-m4-pro.md) | [JSON](apple-m4-pro.json) | [Chart](apple-m4-pro.svg) |
| Homebrew 3.53.4 | [Table](homebrew-m4-pro.md) | [JSON](homebrew-m4-pro.json) | [Chart](homebrew-m4-pro.svg) |

[Workload definitions](../README.md) · [Harness](../run.py) · [Verifier](../verify.py)

## How results changed with size

Each cell counts workloads where Blood had a lower median time, including small differences within the observed spread. The startup baseline has no event count and is excluded. The workloads represent different amounts of work, so these counts cannot be combined into an overall speed ratio.

| Events | CLI vs Apple | CLI vs Homebrew | In memory vs Apple | In memory vs Homebrew |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 12 of 17 | 11 of 17 | 8 of 14 | 10 of 14 |
| 5,000 | 8 of 17 | 7 of 17 | 6 of 14 | 10 of 14 |
| 20,000 | 6 of 17 | 6 of 17 | 5 of 14 | 6 of 14 |
| 100,000 | 6 of 17 | 6 of 17 | 3 of 14 | 3 of 14 |

At 100,000 events, the lower median in each of the 31 scaled workloads belonged to the same engine in both runs. In memory, Blood's clearest leads were grouped aggregation and bounded sorting. Primary-key probes were close against Homebrew, with a 0.459 ms Blood median and a 0.470 ms SQLite median for 400 statements. SQLite had lower median times for the other eleven in-memory batches.

The runs took place separately. Differences between builds can reflect compilation options, system load, file layout and other factors in addition to the SQLite version. Even the same Blood binary has different timings across runs. Compare each engine with the reference from its own run.

## What was measured

The [measured revision](https://github.com/AakarSharma/blood-sqlite/commit/1a2363ad1717fa1786b4d09cce587f53f2e02e3d) was built from a clean checkout on December 30, 2026. The data is synthetic. The results describe this machine, these builds and these SQL batches.

| Component | Configuration |
| --- | --- |
| Machine | Apple M4 Pro, 14 logical CPUs, 48 GiB unified memory |
| Host | macOS 26.5.2, arm64 |
| Blood | 0.0.28, compiler `43475fb3`, release build with `--opt 3` |
| SQLite | Apple SQLite 3.51.0 and Homebrew SQLite 3.53.4. Within each run the CLI and linked library returned the same SQLite source ID. |
| SQLite file settings | 4,096-byte pages, DELETE journal mode, synchronous 2 (FULL) |
| Timing adapter | Apple Clang 21.0.0, C11, `-O2`, linked to `libsqlite3` |
| Runner | Python 3.8.18, standard library |
| Data | 32 teams and 1,000 / 5,000 / 20,000 / 100,000 events, 128 index buckets |
| Samples | Two warm-up pairs and ten measured pairs per case. The engine running first alternates. |

Each scale has 17 CLI workloads and 14 in-memory workloads. One additional startup measurement brings the total to 125 cases per build. Across the two builds the runner recorded 2,500 measured pairs and 500 warm-up pairs. The tables report the median and the median absolute deviation of ten elapsed times for each engine. The ratio is SQLite median time divided by Blood median time. Ratios above 1 favor Blood. A workload can include many statements. For example, one key-lookup batch contains 200 hits and 200 misses.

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

To audit the two published reports, run the following on the current main branch.

```sh
python3 bench/verify.py bench/results/apple-m4-pro.json --live
python3 bench/verify.py bench/results/homebrew-m4-pro.json --live
```

The verifier regenerates SQL, checks every paired measurement and recomputes the statistics. Live replay also compares SQLite's output and final database contents against the recorded digests. Add `--exact-fixtures` only when using the same SQLite build and settings. Other builds may generate a different file layout with the same logical data. The JSON includes the precise compiler, executable hashes, SQLite source IDs, fixture settings and raw warm-up and measured durations.

### Run against a separate SQLite installation

The second run used the Homebrew SQLite CLI and library from the same installation. The CLI path controls the command-line reference. The header and library search paths control what the C adapter builds against. The raw reports record the SQLite source ID returned by each executable. Compare those IDs when testing with another installation.

```sh
prefix=$(brew --prefix sqlite)
CPATH="$prefix/include" LIBRARY_PATH="$prefix/lib" \
  python3 bench/run.py --reference "$prefix/bin/sqlite3" \
  --rows 1000 5000 20000 100000 --runs 10 --warmups 2 \
  --blood-compiler .local/toolchain/blood --json build/homebrew.json > build/homebrew.md
python3 bench/verify.py build/homebrew.json --live --reference "$prefix/bin/sqlite3"
```

The installed version may differ from the one measured here. The [report tests](../test_published.py) compare the candidate executable hash, workload SQL, input sizes, actions, expected output and final state across the two recorded runs. The tests also regenerate both Markdown tables and both charts from the paired samples.
