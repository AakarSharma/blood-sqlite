# Peak resident memory

Separate macOS CLI run at 100,000 events against SQLite 3.55.0. Each value is the median of 6 peak resident set sizes in MiB, measured with `/usr/bin/time -l` after the normal correctness preflight. Each sample runs a fresh process. Every possible ordering of the executables is represented equally often for each workload. RSS includes the runtime, executable pages, input, data and output buffers. This measures the entire CLI process. File reopens for verification run separately. These samples do not enter the latency reports.

| CLI workload | SQLite (MiB) | Blood (MiB) |
| --- | ---: | ---: |
| Startup and constant query | 2.70 | 2.53 |
| Memory bulk insert | 9.39 | 9.44 |
| File bulk create | 7.47 | 12.95 |
| File bulk append | 4.45 | 12.75 |
| File small commits | 2.91 | 9.41 |
| File indexed update commit | 3.50 | 10.73 |
| File range delete commit | 3.41 | 10.57 |
| File update and delete rollback | 3.00 | 3.02 |
| File key hits and misses | 3.62 | 3.06 |
| File secondary index | 5.17 | 4.86 |
| File primary key ranges | 2.98 | 3.03 |
| File aggregate | 5.20 | 3.52 |
| File numeric filter | 5.17 | 3.83 |
| File text filter | 5.20 | 5.03 |
| File group by | 7.25 | 3.86 |
| File inner join | 2.94 | 3.05 |
| File sort with limit | 5.36 | 5.20 |
| File top 3 per team | 7.36 | 3.81 |
| File filtered aggregate | 7.25 | 3.97 |
| File date bucketing | 7.23 | 5.00 |
| File json extraction | 5.22 | 3.70 |
| File reopen and key hit | 2.86 | 2.77 |
