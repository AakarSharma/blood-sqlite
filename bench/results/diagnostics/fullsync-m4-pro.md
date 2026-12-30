# File writes with full flushes requested on macOS

This separate experiment uses the same SQL, fixtures, alternating engine order, result checks and file integrity checks as the [default comparison](../upstream-m4-pro.md). Each SQLite connection runs [`PRAGMA fullfsync=ON`](https://sqlite.org/pragma.html#pragma_fullfsync) via `-cmd`, including that startup cost in the measurement. Blood keeps its default synced replacement. The two engines still use different commit protocols. These timings do not establish equal crash safety.

SQLite 3.55.0 and Blood on Darwin arm64. Median milliseconds ± median absolute deviation across 10 measured pairs after 2 warm-ups. Ratios above 1 favor Blood. Rollback is included as a control without a commit.

| File workload | Rows | SQLite fullfsync | Blood | SQLite / Blood |
| --- | ---: | ---: | ---: | ---: |
| File bulk create | 1,000 | 17.059 ± 0.370 | 11.731 ± 0.192 | 1.45× |
| File bulk append | 1,000 | 15.264 ± 0.411 | 10.915 ± 0.283 | 1.40× |
| File small commits | 1,000 | 53.248 ± 1.628 | 36.342 ± 0.885 | 1.47× |
| File indexed update commit | 1,000 | 15.100 ± 0.166 | 10.932 ± 0.171 | 1.38× |
| File range delete commit | 1,000 | 15.202 ± 0.155 | 10.964 ± 0.220 | 1.39× |
| File update and delete rollback | 1,000 | 2.668 ± 0.122 | 2.383 ± 0.036 | 1.12× |
| File bulk create | 5,000 | 17.376 ± 0.311 | 12.185 ± 0.224 | 1.43× |
| File bulk append | 5,000 | 15.772 ± 0.290 | 11.150 ± 0.259 | 1.41× |
| File small commits | 5,000 | 51.818 ± 0.760 | 36.040 ± 0.558 | 1.44× |
| File indexed update commit | 5,000 | 16.665 ± 0.898 | 11.957 ± 0.232 | 1.39× |
| File range delete commit | 5,000 | 15.089 ± 0.240 | 11.307 ± 0.506 | 1.33× |
| File update and delete rollback | 5,000 | 3.171 ± 0.059 | 2.899 ± 0.047 | 1.09× |
| File bulk create | 20,000 | 26.548 ± 0.496 | 19.142 ± 0.386 | 1.39× |
| File bulk append | 20,000 | 16.520 ± 0.253 | 13.102 ± 0.208 | 1.26× |
| File small commits | 20,000 | 52.433 ± 0.771 | 37.514 ± 0.849 | 1.40× |
| File indexed update commit | 20,000 | 15.466 ± 0.520 | 12.375 ± 0.246 | 1.25× |
| File range delete commit | 20,000 | 15.226 ± 0.128 | 12.152 ± 0.257 | 1.25× |
| File update and delete rollback | 20,000 | 3.215 ± 0.305 | 3.093 ± 0.083 | 1.04× |
| File bulk create | 100,000 | 79.872 ± 0.520 | 47.676 ± 0.730 | 1.68× |
| File bulk append | 100,000 | 20.174 ± 0.987 | 20.829 ± 0.550 | 0.97× |
| File small commits | 100,000 | 53.945 ± 1.582 | 57.127 ± 0.634 | 0.94× |
| File indexed update commit | 100,000 | 16.606 ± 0.283 | 20.848 ± 1.147 | 0.80× |
| File range delete commit | 100,000 | 16.652 ± 0.643 | 19.779 ± 0.629 | 0.84× |
| File update and delete rollback | 100,000 | 3.706 ± 0.236 | 6.646 ± 0.154 | 0.56× |
