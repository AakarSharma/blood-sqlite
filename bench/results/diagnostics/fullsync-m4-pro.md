# File writes with full flushes requested on macOS

This separate experiment uses the same SQL, fixtures, alternating engine order, result checks and file integrity checks as the [default comparison](../upstream-m4-pro.md). Each SQLite connection runs [`PRAGMA fullfsync=ON`](https://sqlite.org/pragma.html#pragma_fullfsync) via `-cmd`, including that startup cost in the measurement. Blood keeps its default synced replacement. The two engines still use different commit protocols. These timings do not establish equal crash safety.

SQLite 3.55.0 and Blood on Darwin arm64. Median milliseconds ± median absolute deviation across 10 measured pairs after 2 warm-ups. Ratios above 1 favor Blood. Rollback is included as a control without a commit.

| File workload | Rows | SQLite fullfsync | Blood | SQLite / Blood |
| --- | ---: | ---: | ---: | ---: |
| File bulk create | 1,000 | 14.410 ± 0.261 | 10.849 ± 0.485 | 1.33× |
| File bulk append | 1,000 | 14.091 ± 0.468 | 10.810 ± 0.124 | 1.30× |
| File small commits | 1,000 | 48.289 ± 1.267 | 33.623 ± 0.782 | 1.44× |
| File indexed update commit | 1,000 | 14.067 ± 0.247 | 10.138 ± 0.559 | 1.39× |
| File range delete commit | 1,000 | 14.019 ± 0.583 | 10.180 ± 0.687 | 1.38× |
| File update and delete rollback | 1,000 | 2.657 ± 0.087 | 2.207 ± 0.053 | 1.20× |
| File bulk create | 5,000 | 16.554 ± 0.498 | 11.582 ± 0.367 | 1.43× |
| File bulk append | 5,000 | 14.750 ± 0.526 | 10.294 ± 0.539 | 1.43× |
| File small commits | 5,000 | 49.061 ± 1.242 | 33.388 ± 1.144 | 1.47× |
| File indexed update commit | 5,000 | 14.390 ± 0.829 | 10.619 ± 0.502 | 1.36× |
| File range delete commit | 5,000 | 14.378 ± 0.378 | 10.652 ± 0.438 | 1.35× |
| File update and delete rollback | 5,000 | 2.650 ± 0.073 | 2.376 ± 0.018 | 1.12× |
| File bulk create | 20,000 | 22.646 ± 1.062 | 16.111 ± 0.211 | 1.41× |
| File bulk append | 20,000 | 15.417 ± 0.307 | 11.290 ± 0.720 | 1.37× |
| File small commits | 20,000 | 48.423 ± 0.566 | 34.481 ± 1.883 | 1.40× |
| File indexed update commit | 20,000 | 14.762 ± 0.509 | 11.086 ± 0.302 | 1.33× |
| File range delete commit | 20,000 | 14.870 ± 0.448 | 10.796 ± 0.514 | 1.38× |
| File update and delete rollback | 20,000 | 2.833 ± 0.033 | 2.879 ± 0.037 | 0.98× |
| File bulk create | 100,000 | 75.558 ± 0.756 | 43.225 ± 0.452 | 1.75× |
| File bulk append | 100,000 | 18.732 ± 0.771 | 13.893 ± 1.083 | 1.35× |
| File small commits | 100,000 | 47.524 ± 1.281 | 39.025 ± 0.994 | 1.22× |
| File indexed update commit | 100,000 | 15.795 ± 0.416 | 14.270 ± 0.485 | 1.11× |
| File range delete commit | 100,000 | 16.149 ± 0.505 | 14.281 ± 0.301 | 1.13× |
| File update and delete rollback | 100,000 | 3.634 ± 0.043 | 5.306 ± 0.062 | 0.68× |
