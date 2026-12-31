# Blood SQLite 0.4.0 benchmarks

[Disk commits](#disk-commits) · [Main results](#main-results) · [Sync policy](#sync-policy) · [Memory](#peak-memory) · [Methods](#what-was-measured) · [Run it yourself](#reproduce-or-audit)

The [same Blood build](https://github.com/AakarSharma/blood-sqlite/tree/fde8ee6fae88caccc16d7bc9b26d3473ab0780c7/engine) ran against three native SQLite builds on one Apple M4 Pro. Against upstream SQLite 3.55.0, Blood had a lower median in **154 of 157 cases**, including **17 of 20** that committed to disk. In the additional 30-workload disk suite, Blood had the lower median in 15 cases and SQLite in 15. The two suites use different data and repetition counts.

## Disk commits

[All 30 workloads with medians and p95](commits-m4-pro.md) · [Paired samples](commits-m4-pro.json) · [Test design](../commits.md) · [Workload definitions](../commit_cases.py)

How much time does it take to change 32 rows? Each of the four update scripts starts one process with a fresh copy of a 12,288-row SQLite file. It updates the same 32 keys, either one transaction per update or one transaction for the whole batch. The second pair of scripts must also maintain an index on the column being changed. For comparison, the last two rows show a new database and an update on a much larger file.

| Workload | SQLite 3.55.0 (ms) | Blood (ms) | SQLite / Blood | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| 32 commits, no secondary index | 11.145 | 8.160 | 1.37× | 1.294 to 1.406 |
| Same updates, one commit | 4.266 | 4.484 | 0.95× | 0.900 to 1.012 |
| 32 commits, with a secondary index | 12.980 | 10.569 | 1.23× | 1.146 to 1.288 |
| Same indexed updates, one commit | 4.524 | 4.486 | 1.01× | 0.979 to 1.101 |
| Create and index 12,288 rows | 10.134 | 7.662 | 1.32× | 1.256 to 1.375 |
| Change one row in a 180,000-row file | 4.463 | 6.027 | 0.74× | 0.692 to 0.769 |

**Blood had a lower median in 15 of 30 cases.** The 95% intervals favored Blood in 7 cases and SQLite in 4. Another 19 spanned parity. Times cover the complete script, including launch, input, parsing, commit and exit. Each ratio divides the SQLite median by the Blood median. Values above 1 favor Blood.

![All 30 default disk workloads with paired block bootstrap intervals](commits-m4-pro.svg)

The runner shuffled workloads. For each workload it chose the first engine at random, then reversed the order in the next pair. It recorded four warm-up pairs and **40 measured pairs per workload**. Each interval resamples two-pair blocks 5,000 times. These are individual intervals on one host with no correction for multiple comparisons. The [detailed table](commits-m4-pro.md) flags order effects, long tails and disagreements between pair counts and medians.

Every one of the **2,640 resulting files**, including warm-ups, was checked outside the clock. Native SQLite ran `PRAGMA integrity_check` and read back the schema and every row. The harness compared them with an independent Python model and checked the page settings and file change counter. For each 32-update comparison the final rows must be identical and the counter must advance by exactly 32 or 1.

### How a commit works

Both CLIs ran with their defaults. SQLite reported DELETE journaling, `synchronous=FULL` and `fullfsync=OFF`. Blood requests ordinary `fsync`. Blood checks the complete input, including index entries and text, before allowing changes. This adds work even when a single row changes. For eligible edits it [patches affected pages](../../docs/file-format.md#small-changes-to-an-existing-file) and can keep a rollback journal open across transactions. Each transaction syncs its own recovery data, updates and commit marker. Other cases use a staged replacement or a copy-on-write clone.

A recent acknowledged commit can be lost on power failure. The engines use different commit protocols. Blood requires exclusive offline use and relies on [native SQLite for hot journal recovery](../../docs/file-format.md#after-an-interruption). Tests that stop a process cannot simulate a power cut.

## Main results

Each cell counts workloads with a lower Blood median. A one-microsecond lead and a large lead each count once. The 20 disk writes are included in the 85 CLI measurements. The chart for each build covers all 18 in-memory SQL batches at 100,000 events.

| SQLite build | In memory | CLI | Total | Disk writes within CLI | Results |
| --- | ---: | ---: | ---: | ---: | --- |
| Upstream 3.55.0 | 72/72 | 82/85 | 154/157 | 17/20 | [Table](upstream-m4-pro.md) · [Samples](upstream-m4-pro.json) · [Chart](upstream-m4-pro.svg) |
| Apple 3.51.0 | 72/72 | 85/85 | 157/157 | 20/20 | [Table](apple-m4-pro.md) · [Samples](apple-m4-pro.json) · [Chart](apple-m4-pro.svg) |
| Homebrew 3.53.4 | 72/72 | 82/85 | 154/157 | 17/20 | [Table](homebrew-m4-pro.md) · [Samples](homebrew-m4-pro.json) · [Chart](homebrew-m4-pro.svg) |

The upstream and Homebrew builds had lower medians than Blood in the same three cases, all at 100,000 events. Those were four small transactions, a 256-row indexed update and a 256-row range delete. Blood had the lower median in all 157 cases against the Apple build. Its smallest lead there was on the 100,000-event range delete. The build configurations and file layouts differ, so these comparisons do not isolate the effect of SQLite version alone.

### How results changed with size

| Events | CLI upstream | CLI Apple | CLI Homebrew | In memory upstream | In memory Apple | In memory Homebrew |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 21 of 21 | 21 of 21 | 21 of 21 | 18 of 18 | 18 of 18 | 18 of 18 |
| 5,000 | 21 of 21 | 21 of 21 | 21 of 21 | 18 of 18 | 18 of 18 | 18 of 18 |
| 20,000 | 21 of 21 | 21 of 21 | 21 of 21 | 18 of 18 | 18 of 18 | 18 of 18 |
| 100,000 | 18 of 21 | 21 of 21 | 18 of 21 | 18 of 18 | 18 of 18 | 18 of 18 |

The startup query has no input rows and appears only in the overall counts. The Apple comparison uses the SQLite version installed on this Mac. The upstream comparison uses the pinned build from the SQLite project.

### All 20 default disk writes in the main suite

Median milliseconds per CLI invocation against upstream SQLite. Creation starts without a file. Append adds 256 events in one transaction. Small commits run four transactions of one update, one delete and one insert each. Indexed updates and range deletes affect the middle 256 events, capped at one eighth of the initial row count. [Inspect the SQL](../workloads.py).

The ratio divides SQLite time by Blood time. W/T/L counts individual pairs with a lower, equal or higher Blood time. The [same paired bootstrap](../README.md#default-disk-commits) uses ten two-pair blocks per case. These intervals have limited precision and no multiple-comparison correction.

Of 20 intervals, 12 favor `blood-sqlite`, 3 favor `sqlite3` and 5 include parity.

| Events | Workload | sqlite3 (ms) | blood-sqlite (ms) | Ratio | 95% interval | W/T/L |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1,000 | File bulk create | 3.524 | 3.012 | 1.170× | 1.147 to 1.193 | 20/0/0 |
| 1,000 | File bulk append | 2.922 | 2.683 | 1.089× | 1.072 to 1.151 | 19/0/1 |
| 1,000 | File small commits | 3.744 | 3.366 | 1.112× | 1.057 to 1.153 | 17/0/3 |
| 1,000 | File indexed update commit | 3.015 | 2.879 | 1.047× | 0.937 to 1.143 | 15/0/5 |
| 1,000 | File range delete commit | 2.881 | 2.755 | 1.046× | 1.017 to 1.135 | 18/0/2 |
| 5,000 | File bulk create | 5.260 | 4.054 | 1.298× | 1.256 to 1.401 | 20/0/0 |
| 5,000 | File bulk append | 3.569 | 3.190 | 1.119× | 1.005 to 1.163 | 17/0/3 |
| 5,000 | File small commits | 3.743 | 3.493 | 1.072× | 1.052 to 1.119 | 17/0/3 |
| 5,000 | File indexed update commit | 3.478 | 3.416 | 1.018× | 0.971 to 1.128 | 14/0/6 |
| 5,000 | File range delete commit | 3.070 | 2.933 | 1.047× | 1.028 to 1.089 | 16/0/4 |
| 20,000 | File bulk create | 13.169 | 8.465 | 1.556× | 1.412 to 1.601 | 20/0/0 |
| 20,000 | File bulk append | 4.232 | 3.478 | 1.217× | 1.136 to 1.278 | 20/0/0 |
| 20,000 | File small commits | 4.371 | 4.226 | 1.034× | 0.983 to 1.091 | 13/0/7 |
| 20,000 | File indexed update commit | 4.053 | 3.778 | 1.073× | 0.945 to 1.130 | 14/0/6 |
| 20,000 | File range delete commit | 3.761 | 3.652 | 1.030× | 0.980 to 1.075 | 15/0/5 |
| 100,000 | File bulk create | 60.676 | 32.450 | 1.870× | 1.821 to 1.897 | 20/0/0 |
| 100,000 | File bulk append | 7.780 | 6.012 | 1.294× | 1.254 to 1.369 | 20/0/0 |
| 100,000 | File small commits | 5.020 | 5.644 | 0.889× | 0.862 to 0.930 | 1/0/19 |
| 100,000 | File indexed update commit | 5.373 | 5.888 | 0.913× | 0.875 to 0.955 | 4/0/16 |
| 100,000 | File range delete commit | 5.181 | 5.752 | 0.901× | 0.872 to 0.957 | 2/0/18 |

The installed SQLite builds ran the same logical workloads. Each produced its own fixture files. Expand either table below for the medians, individual paired wins and uncertainty intervals. The [analysis script](../disk_summary.py) regenerates these tables from the corresponding JSON files.

<details>
<summary>Apple 3.51.0 · all 20 disk writes</summary>

Of 20 intervals, 18 favor `blood-sqlite`, 0 favor `sqlite3` and 2 include parity.

| Events | Workload | sqlite3 (ms) | blood-sqlite (ms) | Ratio | 95% interval | W/T/L |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1,000 | File bulk create | 3.995 | 2.986 | 1.338× | 1.289 to 1.409 | 20/0/0 |
| 1,000 | File bulk append | 3.825 | 2.895 | 1.322× | 1.276 to 1.346 | 20/0/0 |
| 1,000 | File small commits | 4.475 | 3.572 | 1.253× | 1.203 to 1.303 | 19/0/1 |
| 1,000 | File indexed update commit | 3.450 | 2.762 | 1.249× | 1.147 to 1.323 | 20/0/0 |
| 1,000 | File range delete commit | 3.705 | 2.946 | 1.258× | 1.168 to 1.295 | 20/0/0 |
| 5,000 | File bulk create | 6.238 | 4.072 | 1.532× | 1.489 to 1.584 | 20/0/0 |
| 5,000 | File bulk append | 3.686 | 2.933 | 1.256× | 1.186 to 1.298 | 20/0/0 |
| 5,000 | File small commits | 4.357 | 3.503 | 1.244× | 1.190 to 1.271 | 20/0/0 |
| 5,000 | File indexed update commit | 3.700 | 2.989 | 1.238× | 1.201 to 1.259 | 19/0/1 |
| 5,000 | File range delete commit | 3.608 | 2.980 | 1.211× | 1.175 to 1.240 | 20/0/0 |
| 20,000 | File bulk create | 16.117 | 8.754 | 1.841× | 1.726 to 1.867 | 20/0/0 |
| 20,000 | File bulk append | 6.616 | 3.691 | 1.792× | 1.675 to 1.901 | 20/0/0 |
| 20,000 | File small commits | 5.233 | 4.282 | 1.222× | 1.138 to 1.298 | 20/0/0 |
| 20,000 | File indexed update commit | 4.442 | 3.655 | 1.215× | 1.178 to 1.268 | 19/0/1 |
| 20,000 | File range delete commit | 4.415 | 3.632 | 1.215× | 1.182 to 1.249 | 20/0/0 |
| 100,000 | File bulk create | 68.484 | 32.780 | 2.089× | 2.058 to 2.119 | 20/0/0 |
| 100,000 | File bulk append | 10.155 | 7.189 | 1.413× | 1.314 to 1.517 | 20/0/0 |
| 100,000 | File small commits | 5.887 | 5.704 | 1.032× | 0.973 to 1.062 | 12/0/8 |
| 100,000 | File indexed update commit | 6.122 | 5.878 | 1.041× | 1.015 to 1.087 | 17/0/3 |
| 100,000 | File range delete commit | 5.968 | 5.817 | 1.026× | 0.993 to 1.068 | 11/0/9 |

</details>

<details>
<summary>Homebrew 3.53.4 · all 20 disk writes</summary>

Of 20 intervals, 17 favor `blood-sqlite`, 0 favor `sqlite3` and 3 include parity.

| Events | Workload | sqlite3 (ms) | blood-sqlite (ms) | Ratio | 95% interval | W/T/L |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1,000 | File bulk create | 5.263 | 4.321 | 1.218× | 1.155 to 1.319 | 19/0/1 |
| 1,000 | File bulk append | 4.750 | 4.036 | 1.177× | 1.057 to 1.253 | 20/0/0 |
| 1,000 | File small commits | 4.581 | 3.651 | 1.255× | 1.161 to 1.353 | 19/0/1 |
| 1,000 | File indexed update commit | 3.649 | 3.047 | 1.197× | 1.120 to 1.244 | 20/0/0 |
| 1,000 | File range delete commit | 3.242 | 2.812 | 1.153× | 1.107 to 1.177 | 19/0/1 |
| 5,000 | File bulk create | 6.077 | 4.061 | 1.496× | 1.459 to 1.528 | 20/0/0 |
| 5,000 | File bulk append | 3.692 | 2.965 | 1.245× | 1.239 to 1.291 | 19/0/1 |
| 5,000 | File small commits | 4.012 | 3.416 | 1.174× | 1.135 to 1.261 | 20/0/0 |
| 5,000 | File indexed update commit | 3.473 | 2.902 | 1.197× | 1.179 to 1.257 | 20/0/0 |
| 5,000 | File range delete commit | 3.270 | 2.838 | 1.152× | 1.123 to 1.206 | 20/0/0 |
| 20,000 | File bulk create | 15.546 | 8.599 | 1.808× | 1.650 to 1.856 | 20/0/0 |
| 20,000 | File bulk append | 4.429 | 3.393 | 1.305× | 1.279 to 1.370 | 20/0/0 |
| 20,000 | File small commits | 4.499 | 3.950 | 1.139× | 1.104 to 1.177 | 19/0/1 |
| 20,000 | File indexed update commit | 3.825 | 3.333 | 1.147× | 1.109 to 1.190 | 20/0/0 |
| 20,000 | File range delete commit | 3.841 | 3.338 | 1.151× | 1.109 to 1.192 | 20/0/0 |
| 100,000 | File bulk create | 69.944 | 32.528 | 2.150× | 2.131 to 2.232 | 20/0/0 |
| 100,000 | File bulk append | 8.254 | 6.107 | 1.351× | 1.291 to 1.438 | 20/0/0 |
| 100,000 | File small commits | 5.176 | 5.519 | 0.938× | 0.884 to 1.019 | 6/0/14 |
| 100,000 | File indexed update commit | 5.710 | 5.869 | 0.973× | 0.919 to 1.052 | 8/0/12 |
| 100,000 | File range delete commit | 5.391 | 5.671 | 0.951× | 0.920 to 1.055 | 7/0/13 |

</details>

### In-memory queries and transactions

![All in-memory batches at 100,000 events against upstream SQLite](upstream-m4-pro.svg)

## Sync policy

The first row repeats the numbers from the default main run above. Each subsequent row is a separate run of all 157 cases against upstream SQLite. The last two columns show the median milliseconds for **four small transactions together** on a 100,000-event database. Smaller numbers are faster.

| Request | Lower Blood medians | Of 20 disk writes | SQLite (ms) | Blood (ms) |
| --- | ---: | ---: | ---: | ---: |
| [Default](upstream-m4-pro.md) | 154/157 | 17/20 | 5.020 | 5.644 |
| [Explicit fsync](diagnostics/fsync-m4-pro.md) | 154/157 | 17/20 | 5.032 | 5.610 |
| [Hardware flush requested](diagnostics/fullsync-m4-pro.md) | 157/157 | 20/20 | 50.349 | 40.761 |

The [ordinary sync run](diagnostics/fsync-m4-pro.json) repeats Blood's default explicitly with `--sync fsync`. The [hardware flush run](diagnostics/fullsync-m4-pro.json) uses `--sync full` and SQLite's [`PRAGMA fullfsync=ON`](https://www.sqlite.org/pragma.html#pragma_fullfsync) on macOS. Blood uses staged file replacement in full mode and can fall back to ordinary `fsync` if the stronger request is unavailable. Neither the number of flushes nor the writer is held fixed between modes. These runs show the cost of the two configurations on this Mac. They do not establish equivalent durability.

A [separate filesystem control](diagnostics/replacement-m4-pro.md) replaces a file with identical bytes in Python. It excludes both SQL engines and uses 24 measured pairs after four warm-ups. These times are independent medians. [Raw phase timings](diagnostics/replacement-m4-pro.json).

| File size | Ordinary fsync | F_FULLFSYNC |
| --- | ---: | ---: |
| 4 KiB | 0.436 ms | 7.898 ms |
| 4 MiB | 1.029 ms | 9.291 ms |

For a 4 KiB file with hardware flushes requested, the file sync took 3.770 ms and the directory sync took 3.693 ms at the median.

## Peak memory

Blood had lower median peak resident memory in 13 of 22 CLI cases. The [full memory table](diagnostics/footprint-m4-pro.md) and [samples](diagnostics/footprint-m4-pro.json) use six launches per engine per workload with `/usr/bin/time -l`. Figures are MiB at 100,000 events. File editing can hold the input, validation data and staged output in memory together.

| Workload | SQLite 3.55.0 | Blood |
| --- | ---: | ---: |
| File bulk create | 7.47 | 12.95 |
| File bulk append | 4.45 | 12.75 |
| File small commits | 2.91 | 9.41 |
| File indexed update commit | 3.50 | 10.73 |
| File range delete commit | 3.41 | 10.57 |
| File reopen and key hit | 2.86 | 2.77 |

## What was measured

All runs used a clean checkout of [`fde8ee6fae88`](https://github.com/AakarSharma/blood-sqlite/commit/fde8ee6fae88caccc16d7bc9b26d3473ab0780c7) on December 31, 2026 UTC. The JSON files record the executable hashes, source IDs, environment and individual paired timings. The Mac also ran ordinary desktop processes, including file synchronization and indexing. There was no CPU isolation or cache eviction. Small differences and tail latencies can reflect other activity on the host.

| Component | Configuration |
| --- | --- |
| Machine | Apple M4 Pro, 14 logical CPUs, 48 GiB unified memory |
| Host | macOS 26.5.2, arm64 |
| Blood | Compiler 0.0.28, revision `43475fb3`, `--release --opt 3` |
| Upstream reference | [SQLite 3.55.0](https://www.sqlite.org/releaselog/3_55_0.html) from verified source, Apple Clang 21.0.0 with `-O3 -DNDEBUG`. The CLI and timer link the same SQLite object. |
| Installed references | Apple SQLite 3.51.0 and Homebrew SQLite 3.53.4. CLI and timer reported matching SQLite source IDs in each comparison. |
| Main database | 4,096-byte pages, DELETE journal mode, SQLite synchronous 2 (FULL) |
| Timing adapter | Apple Clang 21.0.0, C11, `-O2` |
| Runner | Python 3.8.18, standard library |
| Main data | 32 teams, 128 indexed buckets, 1,000 to 100,000 events |
| Dedicated disk data | Seed 730921, 1,536 to 180,000 initial rows, 1 to 16 KiB pages and two creation scripts |

Each main dataset has 21 CLI workloads and 18 in-memory SQL workloads. Four sizes plus one startup query give 157 cases per build. Across the three default runs there are **9,420 measured pairs** and **1,884 warm-up pairs**. Each case alternates launch order, discards the first four pairs from the statistics and reports the median and median absolute deviation over 20 measured pairs. Warm-ups receive the same validation as measured samples.

**CLI wall time** includes startup, opening the database, SQL input, execution, output capture and process exit. Each run uses a fresh process. File preparation and validation are outside the clock. Copies and input checks can warm the filesystem cache. Small operations can spend most of their time starting the process.

**In-memory SQL time** starts after each process has loaded the same data. This includes parsing, execution and formatting the result. Flushing standard output and destroying the database happen outside that interval. Write batches include small validation queries. [Measurement protocol](../README.md).

## Correctness checks

Every timed batch must pass its result checks. Native SQLite separately verifies the database contents and integrity of saved files. The [process interruption tests](../../tests/journal_recovery.py) stop Blood at five points in each of two consecutive transactions, including a partial database page write. Native SQLite must recover the expected rows, file length and counters and pass its integrity check. The [fault tests](../../tests/journal_native.blood.fixture) also exercise short writes, failed syncs and changed files.

All 295 Blood tests passed in release mode, in the VM, with AddressSanitizer and with UndefinedBehaviorSanitizer. In the extended differential run, 339 cases covering 73,804 SQL statements matched each of the three SQLite builds. Each build also passed the ten interruption checks on a 32,768-row file. To repeat the extended run, use the 64 seeds below and choose the SQLite executable to compare.

```sh
(
  set --
  for seed in $(seq 10 73); do set -- "$@" --seed "$seed"; done
  python3 tests/differential.py --rounds 40 --sqlite build/sqlite-3.55.0/sqlite3 "$@"
)
```

## Interpreting the results

The [engine](../../docs/architecture.md#reducing-work-per-row) specializes common SQL shapes. Small integer keys can use compact index lists. Ordered literal inserts can use a bulk importer. Top-three queries can keep a few candidates per team while scanning. Different data distributions, mixed types and general joins can produce different results.

These tests use a subset of SQL, synthetic data and a single host. They exclude concurrent writers, cold starts after a reboot, network filesystems and physical power loss. The benchmark measures two implementations, each with its own feature set, validation work and storage policies. It cannot isolate the effect of the programming language.

## Reproduce or audit

Use a fresh checkout of the [measured revision](https://github.com/AakarSharma/blood-sqlite/commit/fde8ee6fae88caccc16d7bc9b26d3473ab0780c7) with a C compiler, Python and SQLite development headers. The [reference builder](../../scripts/build_sqlite.py) downloads the SQLite amalgamation, verifies its checksum and builds the CLI and timing adapter. Use new paths for each run.

```sh
make bootstrap
make
make sqlite-reference
ref=build/sqlite-3.55.0
python3 bench/commits.py --reference "$ref/sqlite3" --candidate build/blood-sqlite \
  --runs 40 --warmups 4 --seed 730921 --blood-compiler .local/toolchain/blood \
  --json build/disk.json > build/disk.md
python3 bench/commits.py --verify build/disk.json --live --reference "$ref/sqlite3"
python3 bench/plot.py build/disk.json > build/disk.svg

python3 bench/run.py --reference "$ref/sqlite3" --sqlite-timer "$ref/sqlite_timer" \
  --rows 1000 5000 20000 100000 --runs 20 --warmups 4 \
  --blood-compiler .local/toolchain/blood --json build/local.json > build/local.md
python3 bench/verify.py build/local.json --live --reference "$ref/sqlite3" --exact-fixtures
python3 bench/plot.py build/local.json > build/local.svg
```

On the benchmark Mac the Apple run used `--reference /usr/bin/sqlite3` with the system library. See [the sync and memory commands](../README.md) for the additional macOS measurements.

To check the published tables, charts and tests, start from the main branch. The live checks below replay the SQL with upstream SQLite and compare the resulting data with the stored digests. The disk suite also rebuilds and checks the SQLite fixtures. They do not remeasure elapsed times.

```sh
make bootstrap
make test
make sqlite-reference
for name in upstream apple homebrew; do
  python3 bench/verify.py "bench/results/$name-m4-pro.json" --live \
    --reference build/sqlite-3.55.0/sqlite3
done
python3 bench/commits.py --verify bench/results/commits-m4-pro.json --live \
  --reference build/sqlite-3.55.0/sqlite3
```

The main verifier accepts `--exact-fixtures` with the original SQLite build and settings. Other builds can produce a different physical layout for the same data.

### Run against a separate SQLite installation

The Homebrew run used the CLI and library from the same installation. The CLI path controls the command-line reference. The header and library search paths control what the C adapter builds against. The raw reports record the SQLite source ID returned by each executable. Compare those IDs when testing with another installation.

```sh
prefix=$(brew --prefix sqlite)
CPATH="$prefix/include" LIBRARY_PATH="$prefix/lib" \
  python3 bench/run.py --reference "$prefix/bin/sqlite3" \
  --rows 1000 5000 20000 100000 --runs 20 --warmups 4 \
  --blood-compiler .local/toolchain/blood --json build/homebrew.json > build/homebrew.md
python3 bench/verify.py build/homebrew.json --live --reference "$prefix/bin/sqlite3"
```

The installed version may differ from the one measured here. The [report tests](../test_published.py) compare the candidate executable hash, workload SQL, input sizes, actions, expected output and final state across all three recorded runs. The tests also regenerate all three Markdown tables and charts from the paired samples.
