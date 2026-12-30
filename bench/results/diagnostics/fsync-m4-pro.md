# File writes with ordinary fsync requested on macOS

This separate experiment uses the same SQL, fixtures, alternating engine order, result checks and file integrity checks as the [default comparison](../upstream-m4-pro.md). SQLite keeps its default `fullfsync=OFF`. Blood runs with [`--sync fsync`](../../../docs/file-format.md#flush-policy), requesting ordinary fsync on both the staged file and its parent directory. This mode gives up the extra drive-cache flush request of Blood's macOS default. The two engines still use different commit protocols. These timings do not establish equal crash safety.

SQLite 3.55.0 and Blood on Darwin arm64. Median milliseconds ± median absolute deviation across 10 measured pairs after 2 warm-ups. Ratios above 1 favor Blood. Rollback is included as a control without a commit.

| File workload | Rows | SQLite | Blood fsync | SQLite / Blood |
| --- | ---: | ---: | ---: | ---: |
| File bulk create | 1,000 | 3.271 ± 0.041 | 2.830 ± 0.037 | 1.16× |
| File bulk append | 1,000 | 2.880 ± 0.023 | 2.634 ± 0.032 | 1.09× |
| File small commits | 1,000 | 3.531 ± 0.064 | 3.197 ± 0.020 | 1.10× |
| File indexed update commit | 1,000 | 2.845 ± 0.066 | 2.580 ± 0.060 | 1.10× |
| File range delete commit | 1,000 | 2.854 ± 0.056 | 2.602 ± 0.066 | 1.10× |
| File update and delete rollback | 1,000 | 2.694 ± 0.037 | 2.294 ± 0.019 | 1.17× |
| File bulk create | 5,000 | 5.044 ± 0.071 | 3.889 ± 0.050 | 1.30× |
| File bulk append | 5,000 | 3.328 ± 0.082 | 2.836 ± 0.058 | 1.17× |
| File small commits | 5,000 | 3.736 ± 0.115 | 3.494 ± 0.033 | 1.07× |
| File indexed update commit | 5,000 | 3.195 ± 0.100 | 2.920 ± 0.113 | 1.09× |
| File range delete commit | 5,000 | 2.922 ± 0.050 | 2.755 ± 0.083 | 1.06× |
| File update and delete rollback | 5,000 | 2.809 ± 0.044 | 2.470 ± 0.053 | 1.14× |
| File bulk create | 20,000 | 12.858 ± 0.094 | 8.808 ± 0.112 | 1.46× |
| File bulk append | 20,000 | 3.999 ± 0.062 | 3.566 ± 0.104 | 1.12× |
| File small commits | 20,000 | 4.137 ± 0.078 | 4.605 ± 0.105 | 0.90× |
| File indexed update commit | 20,000 | 3.450 ± 0.055 | 3.444 ± 0.030 | 1.00× |
| File range delete commit | 20,000 | 4.190 ± 0.105 | 4.211 ± 0.245 | 1.00× |
| File update and delete rollback | 20,000 | 2.993 ± 0.051 | 2.962 ± 0.057 | 1.01× |
| File bulk create | 100,000 | 58.803 ± 0.308 | 35.095 ± 0.162 | 1.68× |
| File bulk append | 100,000 | 6.810 ± 0.117 | 7.051 ± 0.049 | 0.97× |
| File small commits | 100,000 | 4.571 ± 0.233 | 11.316 ± 0.577 | 0.40× |
| File indexed update commit | 100,000 | 4.681 ± 0.156 | 7.372 ± 0.057 | 0.63× |
| File range delete commit | 100,000 | 4.595 ± 0.091 | 7.132 ± 0.080 | 0.64× |
| File update and delete rollback | 100,000 | 3.629 ± 0.114 | 5.315 ± 0.117 | 0.68× |
