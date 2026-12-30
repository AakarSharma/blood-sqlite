# File writes with ordinary fsync requested on macOS

This separate experiment uses the same SQL, fixtures, alternating engine order, result checks and file integrity checks as the [default comparison](../upstream-m4-pro.md). SQLite keeps its default `fullfsync=OFF`. Blood runs with [`--sync fsync`](../../../docs/file-format.md#flush-policy), requesting ordinary fsync on both the staged file and its parent directory. This mode gives up the extra drive-cache flush request of Blood's macOS default. The two engines still use different commit protocols. These timings do not establish equal crash safety.

SQLite 3.55.0 and Blood on Darwin arm64. Median milliseconds ± median absolute deviation across 10 measured pairs after 2 warm-ups. Ratios above 1 favor Blood. Rollback is included as a control without a commit.

| File workload | Rows | SQLite | Blood fsync | SQLite / Blood |
| --- | ---: | ---: | ---: | ---: |
| File bulk create | 1,000 | 3.082 ± 0.060 | 2.582 ± 0.037 | 1.19× |
| File bulk append | 1,000 | 2.782 ± 0.045 | 2.557 ± 0.054 | 1.09× |
| File small commits | 1,000 | 3.532 ± 0.132 | 3.255 ± 0.106 | 1.08× |
| File indexed update commit | 1,000 | 2.766 ± 0.084 | 2.574 ± 0.079 | 1.07× |
| File range delete commit | 1,000 | 2.628 ± 0.094 | 2.490 ± 0.120 | 1.06× |
| File update and delete rollback | 1,000 | 2.491 ± 0.055 | 2.147 ± 0.055 | 1.16× |
| File bulk create | 5,000 | 4.940 ± 0.059 | 3.856 ± 0.040 | 1.28× |
| File bulk append | 5,000 | 3.068 ± 0.018 | 2.787 ± 0.022 | 1.10× |
| File small commits | 5,000 | 3.822 ± 0.273 | 3.707 ± 0.216 | 1.03× |
| File indexed update commit | 5,000 | 2.889 ± 0.079 | 2.751 ± 0.033 | 1.05× |
| File range delete commit | 5,000 | 2.747 ± 0.039 | 2.699 ± 0.086 | 1.02× |
| File update and delete rollback | 5,000 | 2.659 ± 0.059 | 2.431 ± 0.026 | 1.09× |
| File bulk create | 20,000 | 13.584 ± 0.613 | 10.109 ± 0.245 | 1.34× |
| File bulk append | 20,000 | 3.695 ± 0.033 | 3.764 ± 0.043 | 0.98× |
| File small commits | 20,000 | 3.934 ± 0.108 | 5.150 ± 0.042 | 0.76× |
| File indexed update commit | 20,000 | 3.232 ± 0.031 | 3.666 ± 0.064 | 0.88× |
| File range delete commit | 20,000 | 3.192 ± 0.070 | 3.629 ± 0.037 | 0.88× |
| File update and delete rollback | 20,000 | 2.905 ± 0.079 | 3.077 ± 0.096 | 0.94× |
| File bulk create | 100,000 | 57.698 ± 0.308 | 36.669 ± 0.274 | 1.57× |
| File bulk append | 100,000 | 6.658 ± 0.194 | 9.030 ± 0.143 | 0.74× |
| File small commits | 100,000 | 4.518 ± 0.096 | 14.668 ± 0.171 | 0.31× |
| File indexed update commit | 100,000 | 4.582 ± 0.117 | 8.879 ± 0.113 | 0.52× |
| File range delete commit | 100,000 | 4.578 ± 0.102 | 8.942 ± 0.051 | 0.51× |
| File update and delete rollback | 100,000 | 3.485 ± 0.053 | 6.495 ± 0.065 | 0.54× |
