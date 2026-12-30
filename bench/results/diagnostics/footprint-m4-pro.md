# Peak resident memory

Separate macOS CLI run at 100,000 events against SQLite 3.55.0. Each value is the median of 6 peak resident set sizes in MiB, measured with `/usr/bin/time -l` after the normal correctness preflight. Earlier Blood came from `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current Blood from `49330a482b7b37bcd42e75beaf8453ddb56331c5`. The earlier executable matches the SHA-256 recorded in the original latency report. Each sample runs a fresh process. Every possible ordering of the executables is represented equally often for each workload. RSS includes the runtime, executable pages, input, data and output buffers. This measures the entire CLI process. File reopens for verification run separately. These samples do not enter the latency reports.

| CLI workload | SQLite (MiB) | Earlier Blood (MiB) | Current Blood (MiB) |
| --- | ---: | ---: | ---: |
| Startup and constant query | 2.70 | 2.12 | 2.31 |
| Memory bulk insert | 9.41 | 50.45 | 9.17 |
| File bulk create | 7.50 | 53.89 | 12.70 |
| File bulk append | 4.48 | 47.69 | 11.09 |
| File small commits | 2.91 | 47.55 | 11.06 |
| File indexed update commit | 3.50 | 47.61 | 11.22 |
| File range delete commit | 3.41 | 44.40 | 11.01 |
| File update and delete rollback | 3.00 | 47.14 | 2.75 |
| File key hits and misses | 3.63 | 6.95 | 2.88 |
| File secondary index | 5.17 | 15.53 | 4.89 |
| File primary key ranges | 2.98 | 6.86 | 2.86 |
| File aggregate | 5.19 | 44.08 | 3.27 |
| File numeric filter | 5.17 | 44.11 | 3.56 |
| File text filter | 5.19 | 44.12 | 4.77 |
| File group by | 7.25 | 44.19 | 3.61 |
| File inner join | 2.95 | 6.61 | 2.81 |
| File sort with limit | 5.38 | 44.13 | 4.97 |
| File top 3 per team | 7.36 | 135.92 | 3.56 |
| File filtered aggregate | 7.26 | 44.10 | 3.72 |
| File date bucketing | 7.25 | 45.30 | 4.72 |
| File json extraction | 5.20 | 44.02 | 3.42 |
| File reopen and key hit | 2.86 | 5.72 | 2.58 |
