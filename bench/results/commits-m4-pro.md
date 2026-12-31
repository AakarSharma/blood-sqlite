# Disk commits with CLI defaults

SQLite 3.55.0 (`34fc8403d2db`) and Blood SQLite 0.4.0 (`4cf689bc80df`) on Darwin arm64. Seed 730921. Each case ran 40 measured pairs after 4 warm-up pairs. Each adjacent block used both launch orders.
Git revision `fde8ee6fae88` with a clean working tree.

**Blood had the lower median in 15 of 30 workloads.** The per-workload intervals favored Blood in 7 and SQLite in 4. Another 19 included parity. These intervals have no correction for multiple comparisons.

Times are milliseconds per complete CLI invocation. Every sample used a missing file or a fresh, checksum-verified copy of a SQLite fixture. The OS cache was left in place. Native SQLite verified integrity, schema and every row after each run. The file change counter had to advance once per intended commit.

SQLite reported DELETE journaling, synchronous=2 and fullfsync=0. Both CLIs used their default commit behavior. These timings do not establish equivalent crash recovery.

Ratios above 1 favor Blood. The 95% intervals use 5,000 paired block resamples for each ratio of medians. W/T/L counts pairs in which Blood was faster, tied or slower. An opposite majority means the paired wins and median ratio favor different engines. An order split means the leading median changes with the starting engine. A long tail means at least one p95 exceeds 1.5 times its median.

| Workload | Starting rows | Rows changed | Page bytes | Commits | SQLite median | SQLite p95 | Blood median | Blood p95 | SQLite / Blood [95% CI] | W/T/L | Flags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| new/indexed | new | 12,288 | default | 1 | 10.134 | 12.379 | 7.662 | 9.214 | 1.323× [1.256, 1.375] | 40/0/0 | — |
| new/plain | new | 49,152 | default | 1 | 23.781 | 26.606 | 20.476 | 24.877 | 1.161× [1.143, 1.193] | 39/0/1 | — |
| small/grow-text | 1,536 | 8 | 1,024 | 1 | 3.700 | 4.752 | 3.435 | 4.648 | 1.077× [0.960, 1.137] | 28/0/12 | CI includes 1, order split |
| small/mixed | 1,536 | 9 | 1,024 | 3 | 4.238 | 5.573 | 3.866 | 4.849 | 1.096× [0.995, 1.170] | 28/0/12 | CI includes 1, order split |
| small/index-fixed | 1,536 | 32 | 1,024 | 1 | 4.091 | 5.393 | 3.693 | 4.806 | 1.108× [1.013, 1.207] | 31/0/9 | — |
| small/index-wide | 1,536 | 32 | 1,024 | 1 | 4.111 | 5.901 | 3.701 | 5.280 | 1.111× [1.022, 1.190] | 27/0/13 | — |
| plain/point | 12,288 | 1 | 4,096 | 1 | 3.949 | 5.379 | 3.895 | 4.764 | 1.014× [0.948, 1.064] | 23/0/17 | CI includes 1, order split |
| plain/batch | 12,288 | 5 | 4,096 | 1 | 3.694 | 5.325 | 4.033 | 5.317 | 0.916× [0.859, 1.021] | 18/0/22 | CI includes 1, order split |
| plain/autocommit | 12,288 | 5 | 4,096 | 5 | 4.513 | 6.223 | 4.349 | 5.659 | 1.038× [0.983, 1.114] | 22/0/18 | CI includes 1, order split |
| plain/by-lane | 12,288 | 108 | 4,096 | 1 | 4.821 | 7.580 | 4.435 | 5.291 | 1.087× [1.028, 1.191] | 31/0/9 | long tail |
| plain/mixed | 12,288 | 9 | 4,096 | 3 | 4.171 | 5.556 | 4.148 | 5.159 | 1.006× [0.965, 1.056] | 21/0/19 | CI includes 1, order split |
| plain/batch-32 | 12,288 | 32 | 4,096 | 1 | 4.266 | 5.923 | 4.484 | 5.512 | 0.951× [0.900, 1.012] | 17/0/23 | CI includes 1 |
| plain/autocommit-32 | 12,288 | 32 | 4,096 | 32 | 11.145 | 19.546 | 8.160 | 10.450 | 1.366× [1.294, 1.406] | 39/0/1 | long tail |
| queue/point | 12,288 | 1 | 4,096 | 1 | 3.761 | 5.139 | 3.945 | 5.054 | 0.953× [0.867, 1.024] | 14/0/26 | CI includes 1, order split |
| queue/batch | 12,288 | 5 | 4,096 | 1 | 3.923 | 5.058 | 3.985 | 5.542 | 0.985× [0.922, 1.062] | 18/0/22 | CI includes 1, order split |
| queue/autocommit | 12,288 | 5 | 4,096 | 5 | 4.612 | 6.308 | 4.692 | 8.153 | 0.983× [0.929, 1.083] | 24/0/16 | CI includes 1, opposite majority, order split, long tail |
| queue/by-lane | 12,288 | 108 | 4,096 | 1 | 4.665 | 5.691 | 4.484 | 5.208 | 1.040× [0.971, 1.121] | 27/0/13 | CI includes 1, order split |
| queue/mixed | 12,288 | 9 | 4,096 | 3 | 4.501 | 5.644 | 4.681 | 5.743 | 0.962× [0.930, 1.036] | 19/0/21 | CI includes 1, order split |
| queue/batch-32 | 12,288 | 32 | 4,096 | 1 | 4.524 | 6.132 | 4.486 | 5.993 | 1.008× [0.979, 1.101] | 24/0/16 | CI includes 1, order split |
| queue/autocommit-32 | 12,288 | 32 | 4,096 | 32 | 12.980 | 15.165 | 10.569 | 12.857 | 1.228× [1.146, 1.288] | 38/0/2 | — |
| queue/index-fixed | 12,288 | 32 | 4,096 | 1 | 4.531 | 5.911 | 4.539 | 5.735 | 0.998× [0.935, 1.084] | 21/0/19 | CI includes 1, opposite majority, order split |
| queue/index-wide | 12,288 | 32 | 4,096 | 1 | 4.330 | 5.535 | 4.326 | 5.357 | 1.001× [0.920, 1.062] | 19/0/21 | CI includes 1, opposite majority, order split |
| queue/delete | 12,288 | 96 | 4,096 | 1 | 4.070 | 5.458 | 4.127 | 7.139 | 0.986× [0.923, 1.042] | 14/0/26 | CI includes 1, order split, long tail |
| queue/grow-text | 12,288 | 8 | 4,096 | 1 | 4.497 | 7.485 | 4.544 | 5.336 | 0.989× [0.928, 1.039] | 20/0/20 | CI includes 1, order split, long tail |
| wide-page/index-fixed | 12,288 | 32 | 16,384 | 1 | 4.382 | 5.452 | 4.398 | 6.255 | 0.996× [0.928, 1.095] | 16/0/24 | CI includes 1, order split |
| wide-page/index-wide | 12,288 | 32 | 16,384 | 1 | 4.589 | 7.583 | 4.703 | 5.791 | 0.976× [0.907, 1.043] | 16/0/24 | CI includes 1, order split, long tail |
| large/index-fixed | 120,000 | 32 | 4,096 | 1 | 6.944 | 8.411 | 8.131 | 10.032 | 0.854× [0.819, 0.870] | 4/0/36 | — |
| large/mixed | 120,000 | 9 | 4,096 | 3 | 5.747 | 8.754 | 7.457 | 8.678 | 0.771× [0.718, 0.874] | 4/0/36 | long tail |
| archive/point | 180,000 | 1 | 8,192 | 1 | 4.463 | 5.324 | 6.027 | 7.155 | 0.741× [0.692, 0.769] | 1/0/39 | — |
| archive/delete | 180,000 | 96 | 8,192 | 1 | 4.300 | 5.450 | 6.115 | 7.911 | 0.703× [0.663, 0.752] | 1/0/39 | — |
