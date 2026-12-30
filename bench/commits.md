# Disk commits with CLI defaults

[commits.py](commits.py) measures a complete file-backed SQL invocation in native SQLite and Blood SQLite. The 30 workloads use a seeded job queue with randomized lanes, quantities, text and edit keys. They are independent of the general benchmark suite.

## Reproduce a run

Use a clean checkout, Python 3.8 or later, and a local disk with room for temporary files. Build both CLIs as described in [the benchmark guide](README.md#build-a-pinned-sqlite-reference). Run from the repository root. Set `TMPDIR` to an existing directory on the filesystem you want to measure if the system temporary directory is unsuitable. An in-memory filesystem would undermine this disk measurement.

```sh
python3 -m unittest discover -s bench -p test_commits.py -v
python3 bench/commits.py \
  --reference build/sqlite-3.55.0/sqlite3 --candidate build/blood-sqlite \
  --blood-compiler .local/toolchain/blood \
  --seed 730921 --warmups 4 --runs 40 \
  --json build/commits.json > build/commits.md
python3 bench/commits.py --verify build/commits.json --live \
  --reference build/sqlite-3.55.0/sqlite3 > build/commits-checked.md
diff -u build/commits.md build/commits-checked.md
python3 bench/plot.py build/commits.json > build/commits.svg
```

Choose new output paths for every run. The JSON writer refuses an existing file. Shell redirection can overwrite an existing Markdown file. Use `--smoke` with separate output paths for four small validation workloads. The smoke report has a distinct type and title. `--timeout` sets a per-process limit in seconds.

## Workloads

All tables have an integer primary key. Indexed tables have one additional ascending index on the integer lane. The same dataset size and seed give the same starting rows and edit keys across index and page variants. Labels include apostrophes and multibyte UTF-8 characters. The [generator](commit_cases.py) fixes the workload plan before timing.

| Group | Starting rows | Page bytes | Secondary index | Operations |
| --- | ---: | ---: | --- | --- |
| new/indexed | Missing file | Default | Yes | Create the table, insert 12,288 rows and build the index in one transaction |
| new/plain | Missing file | Default | No | Create the table and insert 49,152 rows in one transaction |
| small | 1,536 | 1,024 | Yes | Text growth, mixed transactions, both index edits |
| plain | 12,288 | 4,096 | No | Point, batch, autocommit, by-lane, mixed, batch-32 and autocommit-32 |
| queue | 12,288 | 4,096 | Yes | Same seven controls, both index edits, delete and text growth |
| wide-page | 12,288 | 16,384 | Yes | Both index edits on the same data and keys as queue |
| large | 120,000 | 4,096 | Yes | Fixed-width index edit and mixed transactions |
| archive | 180,000 | 8,192 | No | Point update and range delete |

- **Point** changes the unindexed quantity of one randomly chosen job. **Batch** and **autocommit** run the same five point updates in one explicit transaction or five implicit transactions.
- **Batch-32** and **autocommit-32** update the lane and quantity of 32 distinct jobs in the same order. Each script runs in a single process. Batch-32 wraps the statements in one transaction, while autocommit-32 commits after each statement. Both must produce identical logical data within a fixture. The file change counter must advance by 1 or 32 respectively. Repeating both scripts on the plain and queue fixtures isolates the cost of maintaining the lane index.
- **By-lane** updates every job in a sampled lane, which exercises a secondary-key predicate with and without an index.
- **Index-fixed** changes 32 randomly chosen lane keys while keeping one-byte integers. **Index-wide** changes the same keys to two-byte integers. Both update the table and secondary index.
- **Grow-text** extends eight distinct labels by roughly 1–2 KiB. **Delete** removes 96 consecutive jobs. **Mixed** performs three transactions, each with an update, delete and insert on distinct keys.

## Timing and checks

The clock uses Python's `perf_counter_ns` around [the shared subprocess runner](run.py), from launch through process exit and output capture. Timings include stdin, parsing, opening the file, all statements and commits. The table reports time per complete script. Each engine starts a new process and receives identical SQL bytes and the same relative filename. SQLite uses `-batch -bail -init /dev/null` to ignore local shell configuration. Blood receives only the filename. Timed scripts contain no PRAGMAs. Each engine retains its own default commit and recovery behavior.

Creation runs start in empty directories. Every edit uses an independent copy of a canonical SQLite fixture. Copying and verifying the entire input checksum before launch can warm the OS cache. There is no cache eviction or persistent connection. Only fixture setup selects a page size, in a separate SQLite process before measurement. A separate read-only settings probe records SQLite's journal, synchronous and fullfsync defaults. The harness requires a synchronized DELETE-journal SQLite build for standalone database files.

Both members finish before either result undergoes validation. Native SQLite checks integrity, schema definitions and all rows in primary-key order, including the storage type and complete bytes of text. The expected digest comes from a separate Python model of each edit. Every final database must have a matching header version and change counter, with the counter advanced once per intended commit. Existing page size and reserved space must survive. The runner rejects sidecars, unexpected output, failed subprocesses, altered inputs, mismatched results and changed executables. A failed run produces no report. These checks cannot establish power-loss durability.

## Read the numbers

Each block shuffles the workload order. For each workload it randomly selects which engine starts the first pair and reverses that order for the next pair. This balances launch positions across every two adjacent pairs. The default run preserves all four warm-up pairs and 40 measured pairs per workload. Warm-ups undergo the same checks and are excluded from statistics. Both counts must be even, with at least two warm-ups and 20 measured pairs.

The ratio divides the SQLite median by the Blood median. Values above one favor Blood. The p95 uses nearest rank, the 38th sorted timing at 40 samples. JSON includes raw nanoseconds, the seed, pair phase and order, block position, median absolute deviations, extrema, per-order ratios, image hashes, expected states and per-sample checks. The seed controls data, keys, launch order and bootstrap draws. Keep the Python version and seed fixed when reproducing the inputs.

Each 95% interval uses 5,000 seeded bootstrap replicates. Each replicate samples whole two-pair blocks with replacement and recomputes the ratio of medians. This keeps both timings from a pair together and both launch positions equally represented. The endpoints are the empirical 2.5th and 97.5th percentiles. These are per-workload intervals for one host and dataset. For example, the batch-32 interval compares the two engines running batch-32. Comparing batch-32 with autocommit-32 within one engine is descriptive. The intervals do not adjust for multiple comparisons, shared system load or drift between runs. With 20 measured blocks, intervals and tail estimates can be noisy.

W/T/L gives Blood's faster, tied and slower pair counts. Flags highlight intervals spanning parity, disagreements between paired majority and median ratio, opposing results depending on launch order, and a p95 over 1.5 times either engine's own median. Use the unrounded samples for close calls.

## Verify a saved report

`--verify FILE` checks the payload checksum, regenerates the input SQL, expected states and full execution schedule, checks every recorded sample and recomputes the statistics and Markdown. Use the workload version recorded in the report. Version 2 includes the 32-update controls. `--live` additionally requires the recorded SQLite build, rebuilds the fixtures, replays the SQL in SQLite and compares its file hashes with every recorded sample. It leaves recorded timings untouched. Blood's output is checked by SQLite during measurement. Historical verification cannot establish the origin of the timing data. Supply `--sha256` with a trusted whole-file digest when available.

The benchmark tests also verify the [published JSON](results/commits-m4-pro.json) and compare the regenerated [table](results/commits-m4-pro.md) and [interval plot](results/commits-m4-pro.svg) with the committed files. This check runs offline and performs no timed measurements.

The report records the checkout revision and dirty status, benchmark script digests, CLI binary digests, SQLite build identity, Blood version, optional compiler metadata and platform details. It excludes local executable paths, hostnames and usernames.
