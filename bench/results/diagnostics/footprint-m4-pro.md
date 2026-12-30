# Peak resident memory

Separate macOS CLI run at 100,000 events against SQLite 3.55.0. Each value is the median of 6 peak resident set sizes in MiB, measured with `/usr/bin/time -l` after the normal correctness preflight. Each sample runs a fresh process. Every possible ordering of the executables is represented equally often for each workload. RSS includes the runtime, executable pages, input, data and output buffers. This measures the entire CLI process. File reopens for verification run separately. These samples do not enter the latency reports.

| CLI workload | SQLite (MiB) | Blood (MiB) |
| --- | ---: | ---: |
| Startup and constant query | 2.70 | 2.31 |
| Memory bulk insert | 9.46 | 9.17 |
| File bulk create | 7.59 | 12.71 |
| File bulk append | 4.48 | 11.09 |
| File small commits | 2.91 | 11.06 |
| File indexed update commit | 3.50 | 11.22 |
| File range delete commit | 3.41 | 11.02 |
| File update and delete rollback | 3.01 | 2.75 |
| File key hits and misses | 3.62 | 2.88 |
| File secondary index | 5.17 | 4.89 |
| File primary key ranges | 2.98 | 2.86 |
| File aggregate | 5.19 | 3.27 |
| File numeric filter | 5.17 | 3.56 |
| File text filter | 5.20 | 4.77 |
| File group by | 7.25 | 3.61 |
| File inner join | 2.95 | 2.81 |
| File sort with limit | 5.50 | 4.97 |
| File top 3 per team | 7.37 | 3.57 |
| File filtered aggregate | 7.27 | 3.72 |
| File date bucketing | 7.27 | 4.73 |
| File json extraction | 5.22 | 3.42 |
| File reopen and key hit | 2.86 | 2.58 |
