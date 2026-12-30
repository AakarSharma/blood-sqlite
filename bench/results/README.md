# Benchmarks on the Apple M4 Pro

One Blood SQLite 0.3.2 binary ran **157 cases against each of three native SQLite builds**. All three comparisons used identical SQL, input rows and parameters. The checked query outputs and final database contents matched across builds. Each run has its own timings for both engines.

| SQLite reference | All 157 cases | Paired samples | 100,000-event in-memory chart |
| --- | --- | --- | --- |
| Upstream 3.55.0 | [Table](upstream-m4-pro.md) | [JSON](upstream-m4-pro.json) | [Chart](upstream-m4-pro.svg) |
| Apple 3.51.0 | [Table](apple-m4-pro.md) | [JSON](apple-m4-pro.json) | [Chart](apple-m4-pro.svg) |
| Homebrew 3.53.4 | [Table](homebrew-m4-pro.md) | [JSON](homebrew-m4-pro.json) | [Chart](homebrew-m4-pro.svg) |

[Workload definitions](../README.md) · [Harness](../run.py) · [Verifier](../verify.py) · [Measured code](https://github.com/AakarSharma/blood-sqlite/tree/49330a482b7b37bcd42e75beaf8453ddb56331c5)

## How results changed with size

Each cell counts cases where **Blood had a lower median**. Workloads contain different amounts of work, so adding up these counts does not give an overall speed ratio. The first table excludes the startup baseline, which has no event count.

| Events | CLI vs upstream | CLI vs Apple | CLI vs Homebrew | In memory vs upstream | In memory vs Apple | In memory vs Homebrew |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 16 of 21 | 16 of 21 | 16 of 21 | 18 of 18 | 18 of 18 | 18 of 18 |
| 5,000 | 16 of 21 | 16 of 21 | 16 of 21 | 18 of 18 | 18 of 18 | 18 of 18 |
| 20,000 | 16 of 21 | 16 of 21 | 16 of 21 | 18 of 18 | 18 of 18 | 18 of 18 |
| 100,000 | 17 of 21 | 17 of 21 | 17 of 21 | 18 of 18 | 18 of 18 | 18 of 18 |

| Type of work | Upstream | Apple | Homebrew |
| --- | ---: | ---: | ---: |
| File queries, including reopen | 56 of 56 | 56 of 56 | 56 of 56 |
| CLI startup and in-memory loads | 5 of 5 | 5 of 5 | 5 of 5 |
| Changes committed to disk | 1 of 20 | 1 of 20 | 1 of 20 |
| File transactions rolled back | 4 of 4 | 4 of 4 | 4 of 4 |
| In-memory SQL after setup | 72 of 72 | 72 of 72 | 72 of 72 |

Against upstream SQLite 3.55.0, Blood finished first in **720 of 720** individual in-memory pairs. Across all three SQLite builds it finished first in **2,155 of 2,160** such pairs. Each case has ten measurements per engine. On Apple SQLite's 1,000-row in-memory rollback, Blood took 0.030 ms and SQLite 0.032 ms. Blood led in seven of ten pairs. Both median absolute deviations round to 0.002 ms, so treat that result as a near tie.

### Compared with version 0.2

The first column of numbers compares each Blood build with the SQLite build timed alongside it. The next two count where Blood itself got faster. The last two require Blood 0.3.2 to be faster in at least eight of the ten measured pairs. This is a consistency check. It does not establish statistical significance.

| SQLite build | Lower medians vs SQLite, 0.2 → 0.3.2 | Faster than 0.2 in memory | Faster than 0.2 in CLI | ≥8 pairs in memory | ≥8 pairs in CLI |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Upstream 3.55.0](progress.md) | 56 → 138 | 71/72 | 72/85 | 72/72 | 66/85 |
| [Apple 3.51.0](progress-apple.md) | 68 → 138 | 70/72 | 76/85 | 71/72 | 66/85 |
| [Homebrew 3.53.4](progress-homebrew.md) | 70 → 138 | 72/72 | 76/85 | 72/72 | 66/85 |

All [earlier reports](https://github.com/AakarSharma/blood-sqlite/tree/36a05a22bebf65d389f21db69df99c2aec6f3b29/bench/results) remain available. Runs took place separately. System load, build options and database layout can affect the timings. Check the median absolute deviations for close results. The revision comparisons show the SQLite median from both runs alongside the two Blood medians.

### Changes since version 0.3.1

At 100,000 events, the update, delete and rollback batch took **3.217 ms**, down from [5.400 ms in 0.3.1](https://github.com/AakarSharma/blood-sqlite/tree/3b7ecb997e9d8f3831a9857fc19363c029cb16df/bench/results). SQLite took 3.853 ms in the latest run. Blood's peak CLI memory for that case went from 7.61 to 2.75 MiB. A [bounded transaction](../../docs/file-format.md#transactions-that-cannot-commit-a-change) that cannot commit can read only the pages it needs. A batch that might commit still requires full validation.

The [0.3.1 comparison](progress-from-v031.md) and [0.3.0 comparison](progress-from-v030.md) report every workload, including regressions. The index reader and writer now reuse short integer key prefixes. Large SQL imports can use narrower text offsets and skip intermediate input allocations. In these separate upstream runs, 26 of 85 CLI medians and 41 of 72 in-memory medians fell from 0.3.1. System load can affect short CLI batches and file flushes.

## Commit cost

The primary runs used each program's defaults. On this Mac, Blood requests a hardware flush for the staged file and its parent directory. SQLite uses its DELETE rollback journal, synchronous FULL and `fullfsync=OFF`. The [two additional runs](../README.md#separate-macos-measurements) each change one program's flush policy. We ran all 157 cases again for each policy. The in-memory commands were unchanged. Only the 20 committing cases need to flush changes to disk. Normal timing variation can also affect the other cases. On file connections the hardware-flush experiment includes SQLite's `-cmd "PRAGMA fullfsync=ON;"` startup cost. The ordinary fsync experiment passes `--sync fsync` to Blood. This relaxes Blood's default request to flush the hardware cache.

| Flush settings | Blood lower median | Of 20 committing batches | SQLite, four commits (ms) | Blood, four commits (ms) |
| --- | ---: | ---: | ---: | ---: |
| [Both defaults](upstream-m4-pro.md) | 138/157 | 1/20 | 4.987 | 41.691 |
| [SQLite fullfsync enabled](diagnostics/fullsync-m4-pro.md) | 157/157 | 20/20 | 48.953 | 42.473 |
| [Blood using ordinary fsync](diagnostics/fsync-m4-pro.md) | 153/157 | 16/20 | 4.930 | 17.420 |

The last two columns time a batch of four small commits at 100,000 events. With SQLite fullfsync enabled, Blood led in **1,564 of 1,570 measured pairs**, including reads and in-memory cases. All 157 medians favored Blood in that run. The smallest ratio of SQLite time to Blood time was 1.05×.

Blood validates the file and replaces the complete database image on each dirty commit. SQLite can update a subset of pages. [Similar flush requests do not imply equal crash safety](../../docs/file-format.md#flush-policy). The experiments measure normal completion. They do not simulate power loss.

### How much do the flushes cost?

In a [separate file replacement experiment](diagnostics/replacement-m4-pro.md) with no SQL, replacing a **4 KiB** file took **7.876 ms** with `F_FULLFSYNC` and **0.334 ms** with `fsync`. The two hardware flush requests accounted for most of that time. The median file flush took 3.772 ms and the median directory flush took 3.732 ms. At **4 MiB**, the median total was 8.314 ms with hardware flushes and 0.931 ms with ordinary fsync.

This helps explain why even a small commit can take several milliseconds on this Mac. The [control](../file_replace.py) uses Python and measures a different process from either SQL engine. Its times cannot be deducted from the SQL results. [Raw samples](diagnostics/replacement-m4-pro.json) include paired timings for each step.

### By workload

At 100,000 events, these ratios divide the SQLite median by the Blood median from the same run. Values above 1 favor Blood. The rollback is a control with no committed change.

| File workload | Defaults | Both request full flushes | Both request ordinary fsync |
| --- | ---: | ---: | ---: |
| Bulk create | 1.33× | 1.81× | 1.71× |
| Bulk append | 0.45× | 1.31× | 1.13× |
| Small commits | 0.12× | 1.15× | 0.28× |
| Indexed update commit | 0.31× | 1.11× | 0.76× |
| Range delete commit | 0.32× | 1.08× | 0.75× |
| Update and delete rollback | 1.20× | 1.19× | 1.24× |

[SQLite fullfsync samples](diagnostics/fullsync-m4-pro.json) · [Blood fsync samples](diagnostics/fsync-m4-pro.json)

## Peak memory

At 100,000 events Blood 0.3.2 used less peak memory than 0.2 in **21 of 22** CLI workloads and less than upstream SQLite in **17 of 22**. Values are median peak resident memory in MiB for a fresh process, including the runtime and input and output buffers. Six repetitions covered all six execution orders. The earlier executable's hash matched the earlier latency report.

| CLI workload | Blood 0.2 | SQLite 3.55.0 | Blood 0.3.2 |
| --- | ---: | ---: | ---: |
| Memory bulk insert | 50.45 | 9.41 | 9.17 |
| File bulk create | 53.89 | 7.50 | 12.70 |
| File small commits | 47.55 | 2.91 | 11.06 |
| File indexed update commit | 47.61 | 3.50 | 11.22 |
| File update and delete rollback | 47.14 | 3.00 | 2.75 |
| File secondary index | 15.53 | 5.17 | 4.89 |
| File numeric filter | 44.11 | 5.17 | 3.56 |
| File text filter | 44.12 | 5.19 | 4.77 |
| File inner join | 6.61 | 2.95 | 2.81 |
| File top 3 per team | 135.92 | 7.36 | 3.56 |

[All 22 measurements](diagnostics/footprint-m4-pro.md) · [Raw resident bytes and execution order](diagnostics/footprint-m4-pro.json)

## What was measured

The [measured revision](https://github.com/AakarSharma/blood-sqlite/commit/49330a482b7b37bcd42e75beaf8453ddb56331c5) was built from a clean checkout on December 30, 2026. The data is synthetic. The results describe this machine, these builds and these SQL batches.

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

## Correctness checks

All 269 Blood tests passed in release mode, in the VM and under both AddressSanitizer and UndefinedBehaviorSanitizer. Seven native filesystem tests cover positioned reads, short reads, noncommitting transactions and failed flushes. The extended differential suite matched 73,804 SQL statements per SQLite build. Run the same 64 seeds from the repository root after building both executables. The benchmark preflight and per-sample comparisons run independently of this suite.

```sh
(
  set --
  for seed in $(seq 10 73); do set -- "$@" --seed "$seed"; done
  python3 tests/differential.py --rounds 40 --sqlite build/sqlite-3.55.0/sqlite3 "$@"
)
```

## Interpreting the results

Blood's [execution paths](../../docs/architecture.md#reducing-work-per-row) depend on the schema, expressions and values. A small integer key space favors compact index lists. Ordered literal inserts can use the bulk importer. The JSON test builds a document from integer fields and extracts a value. Arbitrary stored JSON, wide mixed-type tables, random inserts and large joins may behave differently.

The harness checks every result against SQLite and validates files after writes. The two extra flush comparisons and the memory samples are separate from the default results. The suite excludes concurrent writers, network filesystems, power-loss recovery and repeated execution of an already prepared statement.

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
