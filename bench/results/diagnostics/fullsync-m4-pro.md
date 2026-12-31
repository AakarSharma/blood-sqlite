# Complete suite with full flushes requested on macOS

Blood had a lower median in **157 of 157 cases**. This is a separate run from the [default comparison](../upstream-m4-pro.md). File-backed SQLite connections run [`PRAGMA fullfsync=ON`](https://sqlite.org/pragma.html#pragma_fullfsync) via `-cmd`. CLI timings include that startup work. File-backed Blood commands pass [`--sync full`](../../../docs/file-format.md#flush-policy) to request `F_FULLFSYNC` with a fallback to `fsync`. Blood uses full image replacement for commits in this mode. All in-memory commands stay unchanged. Each timing was collected again, including reads and in-memory workloads. The two commit protocols provide different recovery guarantees.

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 20 measured pairs after 4 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fde8ee6fae88` with a clean working tree.

## CLI wall time

SQLite CLI 3.55.0 (`34fc8403d2db`) and Blood SQLite (`4cf689bc80df`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.267 ± 0.041 | 2.198 ± 0.053 | 1.03× |
| Memory bulk insert | 1,000 | 2.859 ± 0.057 | 2.496 ± 0.041 | 1.15× |
| File bulk create | 1,000 | 15.020 ± 0.674 | 10.242 ± 0.641 | 1.47× |
| File bulk append | 1,000 | 13.972 ± 0.656 | 10.586 ± 0.641 | 1.32× |
| File small commits | 1,000 | 55.914 ± 2.765 | 42.615 ± 3.239 | 1.31× |
| File indexed update commit | 1,000 | 15.492 ± 0.480 | 10.753 ± 0.462 | 1.44× |
| File range delete commit | 1,000 | 14.734 ± 0.710 | 10.797 ± 0.776 | 1.36× |
| File update and delete rollback | 1,000 | 2.833 ± 0.107 | 2.498 ± 0.084 | 1.13× |
| File key hits and misses | 1,000 | 4.391 ± 0.057 | 2.802 ± 0.031 | 1.57× |
| File secondary index | 1,000 | 2.804 ± 0.071 | 2.466 ± 0.102 | 1.14× |
| File primary key ranges | 1,000 | 3.089 ± 0.060 | 2.519 ± 0.050 | 1.23× |
| File aggregate | 1,000 | 2.870 ± 0.051 | 2.494 ± 0.042 | 1.15× |
| File numeric filter | 1,000 | 2.897 ± 0.070 | 2.546 ± 0.048 | 1.14× |
| File text filter | 1,000 | 3.045 ± 0.067 | 2.537 ± 0.053 | 1.20× |
| File group by | 1,000 | 3.187 ± 0.068 | 2.531 ± 0.039 | 1.26× |
| File inner join | 1,000 | 3.143 ± 0.039 | 2.539 ± 0.049 | 1.24× |
| File sort with limit | 1,000 | 2.901 ± 0.074 | 2.490 ± 0.048 | 1.16× |
| File top 3 per team | 1,000 | 2.986 ± 0.142 | 2.540 ± 0.092 | 1.18× |
| File filtered aggregate | 1,000 | 3.938 ± 0.268 | 3.590 ± 0.281 | 1.10× |
| File date bucketing | 1,000 | 3.733 ± 0.129 | 3.601 ± 0.235 | 1.04× |
| File json extraction | 1,000 | 3.488 ± 0.132 | 3.194 ± 0.169 | 1.09× |
| File reopen and key hit | 1,000 | 3.205 ± 0.219 | 2.895 ± 0.214 | 1.11× |
| Memory bulk insert | 5,000 | 5.273 ± 0.204 | 4.080 ± 0.234 | 1.29× |
| File bulk create | 5,000 | 18.407 ± 0.883 | 12.789 ± 0.411 | 1.44× |
| File bulk append | 5,000 | 17.334 ± 2.587 | 11.674 ± 1.597 | 1.48× |
| File small commits | 5,000 | 52.734 ± 2.453 | 34.861 ± 1.398 | 1.51× |
| File indexed update commit | 5,000 | 14.123 ± 0.897 | 10.776 ± 0.495 | 1.31× |
| File range delete commit | 5,000 | 15.382 ± 0.786 | 11.162 ± 0.712 | 1.38× |
| File update and delete rollback | 5,000 | 2.989 ± 0.096 | 2.524 ± 0.071 | 1.18× |
| File key hits and misses | 5,000 | 4.342 ± 0.081 | 2.777 ± 0.044 | 1.56× |
| File secondary index | 5,000 | 3.083 ± 0.125 | 2.606 ± 0.100 | 1.18× |
| File primary key ranges | 5,000 | 3.062 ± 0.133 | 2.568 ± 0.143 | 1.19× |
| File aggregate | 5,000 | 3.713 ± 0.046 | 2.611 ± 0.096 | 1.42× |
| File numeric filter | 5,000 | 4.203 ± 0.286 | 3.063 ± 0.261 | 1.37× |
| File text filter | 5,000 | 4.414 ± 0.053 | 2.921 ± 0.101 | 1.51× |
| File group by | 5,000 | 5.652 ± 0.087 | 2.904 ± 0.078 | 1.95× |
| File inner join | 5,000 | 3.228 ± 0.055 | 2.586 ± 0.064 | 1.25× |
| File sort with limit | 5,000 | 3.711 ± 0.062 | 2.729 ± 0.053 | 1.36× |
| File top 3 per team | 5,000 | 4.141 ± 0.047 | 2.557 ± 0.042 | 1.62× |
| File filtered aggregate | 5,000 | 3.315 ± 0.058 | 2.515 ± 0.045 | 1.32× |
| File date bucketing | 5,000 | 3.054 ± 0.036 | 2.470 ± 0.043 | 1.24× |
| File json extraction | 5,000 | 3.436 ± 0.033 | 2.550 ± 0.039 | 1.35× |
| File reopen and key hit | 5,000 | 2.453 ± 0.040 | 2.261 ± 0.061 | 1.08× |
| Memory bulk insert | 20,000 | 12.356 ± 0.130 | 7.700 ± 0.111 | 1.60× |
| File bulk create | 20,000 | 26.667 ± 0.500 | 17.315 ± 1.329 | 1.54× |
| File bulk append | 20,000 | 16.341 ± 0.918 | 11.745 ± 0.379 | 1.39× |
| File small commits | 20,000 | 52.322 ± 2.798 | 35.419 ± 1.967 | 1.48× |
| File indexed update commit | 20,000 | 17.239 ± 1.891 | 12.326 ± 0.735 | 1.40× |
| File range delete commit | 20,000 | 14.822 ± 0.697 | 10.931 ± 0.539 | 1.36× |
| File update and delete rollback | 20,000 | 3.256 ± 0.078 | 2.709 ± 0.059 | 1.20× |
| File key hits and misses | 20,000 | 4.411 ± 0.072 | 2.895 ± 0.052 | 1.52× |
| File secondary index | 20,000 | 4.105 ± 0.041 | 3.009 ± 0.050 | 1.36× |
| File primary key ranges | 20,000 | 3.177 ± 0.121 | 2.599 ± 0.082 | 1.22× |
| File aggregate | 20,000 | 7.419 ± 0.072 | 3.144 ± 0.097 | 2.36× |
| File numeric filter | 20,000 | 7.741 ± 0.057 | 3.732 ± 0.092 | 2.07× |
| File text filter | 20,000 | 10.050 ± 0.094 | 4.370 ± 0.058 | 2.30× |
| File group by | 20,000 | 16.491 ± 0.179 | 3.971 ± 0.090 | 4.15× |
| File inner join | 20,000 | 3.109 ± 0.059 | 2.552 ± 0.029 | 1.22× |
| File sort with limit | 20,000 | 6.167 ± 0.154 | 3.242 ± 0.164 | 1.90× |
| File top 3 per team | 20,000 | 9.732 ± 0.129 | 3.236 ± 0.100 | 3.01× |
| File filtered aggregate | 20,000 | 6.663 ± 0.074 | 3.348 ± 0.093 | 1.99× |
| File date bucketing | 20,000 | 5.229 ± 0.048 | 3.143 ± 0.066 | 1.66× |
| File json extraction | 20,000 | 6.660 ± 0.080 | 3.489 ± 0.079 | 1.91× |
| File reopen and key hit | 20,000 | 2.517 ± 0.050 | 2.373 ± 0.020 | 1.06× |
| Memory bulk insert | 100,000 | 57.409 ± 0.653 | 30.245 ± 0.418 | 1.90× |
| File bulk create | 100,000 | 88.906 ± 2.567 | 42.144 ± 1.467 | 2.11× |
| File bulk append | 100,000 | 19.627 ± 1.172 | 14.404 ± 1.124 | 1.36× |
| File small commits | 100,000 | 50.349 ± 2.523 | 40.761 ± 1.721 | 1.24× |
| File indexed update commit | 100,000 | 18.966 ± 1.731 | 15.494 ± 1.697 | 1.22× |
| File range delete commit | 100,000 | 18.540 ± 1.183 | 15.776 ± 1.423 | 1.18× |
| File update and delete rollback | 100,000 | 4.009 ± 0.431 | 3.387 ± 0.251 | 1.18× |
| File key hits and misses | 100,000 | 5.005 ± 0.059 | 3.340 ± 0.103 | 1.50× |
| File secondary index | 100,000 | 17.271 ± 0.157 | 5.521 ± 0.145 | 3.13× |
| File primary key ranges | 100,000 | 3.534 ± 0.075 | 2.945 ± 0.054 | 1.20× |
| File aggregate | 100,000 | 28.859 ± 0.541 | 5.880 ± 0.161 | 4.91× |
| File numeric filter | 100,000 | 31.805 ± 0.287 | 8.949 ± 0.218 | 3.55× |
| File text filter | 100,000 | 44.242 ± 1.079 | 12.119 ± 0.159 | 3.65× |
| File group by | 100,000 | 103.535 ± 1.319 | 10.949 ± 0.140 | 9.46× |
| File inner join | 100,000 | 3.347 ± 0.084 | 2.726 ± 0.041 | 1.23× |
| File sort with limit | 100,000 | 21.272 ± 0.200 | 6.387 ± 0.058 | 3.33× |
| File top 3 per team | 100,000 | 46.084 ± 0.621 | 6.451 ± 0.105 | 7.14× |
| File filtered aggregate | 100,000 | 31.513 ± 0.785 | 6.992 ± 0.180 | 4.51× |
| File date bucketing | 100,000 | 20.302 ± 0.386 | 5.959 ± 0.119 | 3.41× |
| File json extraction | 100,000 | 23.762 ± 0.425 | 7.825 ± 0.119 | 3.04× |
| File reopen and key hit | 100,000 | 2.802 ± 0.104 | 2.677 ± 0.102 | 1.05× |

## Steady-state SQL time

SQLite library 3.55.0 (`a5b51c3813d5`) and Blood SQLite (`4cf689bc80df`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.322 ± 0.003 | 0.284 ± 0.003 | 1.13× |
| Secondary index | 1,000 | 0.080 ± 0.001 | 0.052 ± 0.001 | 1.55× |
| Primary key ranges | 1,000 | 0.235 ± 0.006 | 0.123 ± 0.003 | 1.91× |
| Aggregate | 1,000 | 0.231 ± 0.004 | 0.038 ± 0.002 | 6.09× |
| Numeric filter | 1,000 | 0.247 ± 0.003 | 0.063 ± 0.002 | 3.94× |
| Text filter | 1,000 | 0.378 ± 0.012 | 0.090 ± 0.003 | 4.22× |
| Group by | 1,000 | 0.590 ± 0.013 | 0.125 ± 0.005 | 4.73× |
| Inner join | 1,000 | 0.281 ± 0.002 | 0.137 ± 0.001 | 2.05× |
| Sort with limit | 1,000 | 0.333 ± 0.005 | 0.092 ± 0.003 | 3.62× |
| Top 3 per team | 1,000 | 0.341 ± 0.003 | 0.063 ± 0.003 | 5.43× |
| Filtered aggregate | 1,000 | 0.173 ± 0.002 | 0.048 ± 0.002 | 3.59× |
| Date bucketing | 1,000 | 0.130 ± 0.002 | 0.030 ± 0.003 | 4.30× |
| JSON extraction | 1,000 | 0.203 ± 0.003 | 0.036 ± 0.003 | 5.69× |
| Bulk append | 1,000 | 0.140 ± 0.002 | 0.051 ± 0.003 | 2.75× |
| Small commits | 1,000 | 0.037 ± 0.001 | 0.030 ± 0.002 | 1.23× |
| Indexed update commit | 1,000 | 0.072 ± 0.001 | 0.034 ± 0.003 | 2.11× |
| Range delete commit | 1,000 | 0.042 ± 0.001 | 0.023 ± 0.002 | 1.82× |
| Update and delete rollback | 1,000 | 0.041 ± 0.001 | 0.031 ± 0.002 | 1.34× |
| Key hits and misses | 5,000 | 0.351 ± 0.006 | 0.285 ± 0.005 | 1.23× |
| Secondary index | 5,000 | 0.271 ± 0.009 | 0.084 ± 0.003 | 3.22× |
| Primary key ranges | 5,000 | 0.231 ± 0.007 | 0.114 ± 0.004 | 2.03× |
| Aggregate | 5,000 | 1.155 ± 0.013 | 0.096 ± 0.002 | 12.08× |
| Numeric filter | 5,000 | 1.230 ± 0.011 | 0.177 ± 0.002 | 6.95× |
| Text filter | 5,000 | 1.841 ± 0.011 | 0.302 ± 0.005 | 6.10× |
| Group by | 5,000 | 2.970 ± 0.031 | 0.322 ± 0.005 | 9.21× |
| Inner join | 5,000 | 0.300 ± 0.007 | 0.134 ± 0.003 | 2.24× |
| Sort with limit | 5,000 | 1.036 ± 0.013 | 0.159 ± 0.004 | 6.50× |
| Top 3 per team | 5,000 | 1.687 ± 0.015 | 0.120 ± 0.006 | 14.10× |
| Filtered aggregate | 5,000 | 0.854 ± 0.007 | 0.102 ± 0.004 | 8.33× |
| Date bucketing | 5,000 | 0.614 ± 0.004 | 0.064 ± 0.003 | 9.64× |
| JSON extraction | 5,000 | 1.011 ± 0.006 | 0.107 ± 0.003 | 9.41× |
| Bulk append | 5,000 | 0.186 ± 0.004 | 0.044 ± 0.003 | 4.22× |
| Small commits | 5,000 | 0.051 ± 0.002 | 0.032 ± 0.003 | 1.56× |
| Indexed update commit | 5,000 | 0.146 ± 0.004 | 0.048 ± 0.003 | 3.05× |
| Range delete commit | 5,000 | 0.081 ± 0.003 | 0.028 ± 0.002 | 2.87× |
| Update and delete rollback | 5,000 | 0.048 ± 0.002 | 0.033 ± 0.003 | 1.47× |
| Key hits and misses | 20,000 | 0.364 ± 0.003 | 0.294 ± 0.006 | 1.24× |
| Secondary index | 20,000 | 1.036 ± 0.004 | 0.238 ± 0.005 | 4.36× |
| Primary key ranges | 20,000 | 0.249 ± 0.006 | 0.122 ± 0.004 | 2.04× |
| Aggregate | 20,000 | 4.690 ± 0.042 | 0.338 ± 0.007 | 13.86× |
| Numeric filter | 20,000 | 4.965 ± 0.046 | 0.662 ± 0.008 | 7.51× |
| Text filter | 20,000 | 7.462 ± 0.072 | 1.207 ± 0.013 | 6.18× |
| Group by | 20,000 | 14.011 ± 0.137 | 1.181 ± 0.018 | 11.86× |
| Inner join | 20,000 | 0.314 ± 0.004 | 0.141 ± 0.006 | 2.22× |
| Sort with limit | 20,000 | 3.435 ± 0.025 | 0.371 ± 0.007 | 9.27× |
| Top 3 per team | 20,000 | 6.992 ± 0.038 | 0.376 ± 0.009 | 18.59× |
| Filtered aggregate | 20,000 | 3.918 ± 0.043 | 0.339 ± 0.008 | 11.56× |
| Date bucketing | 20,000 | 2.526 ± 0.024 | 0.229 ± 0.012 | 11.01× |
| JSON extraction | 20,000 | 4.037 ± 0.028 | 0.408 ± 0.004 | 9.89× |
| Bulk append | 20,000 | 0.281 ± 0.005 | 0.051 ± 0.002 | 5.49× |
| Small commits | 20,000 | 0.062 ± 0.002 | 0.036 ± 0.005 | 1.74× |
| Indexed update commit | 20,000 | 0.173 ± 0.005 | 0.062 ± 0.003 | 2.82× |
| Range delete commit | 20,000 | 0.112 ± 0.003 | 0.047 ± 0.003 | 2.35× |
| Update and delete rollback | 20,000 | 0.058 ± 0.003 | 0.040 ± 0.004 | 1.45× |
| Key hits and misses | 100,000 | 0.384 ± 0.011 | 0.336 ± 0.009 | 1.14× |
| Secondary index | 100,000 | 5.324 ± 0.045 | 2.510 ± 0.153 | 2.12× |
| Primary key ranges | 100,000 | 0.249 ± 0.008 | 0.156 ± 0.005 | 1.60× |
| Aggregate | 100,000 | 23.683 ± 0.319 | 4.877 ± 0.206 | 4.86× |
| Numeric filter | 100,000 | 25.121 ± 0.295 | 6.414 ± 0.398 | 3.92× |
| Text filter | 100,000 | 37.754 ± 0.162 | 12.531 ± 0.514 | 3.01× |
| Group by | 100,000 | 98.535 ± 2.623 | 13.638 ± 0.865 | 7.22× |
| Inner join | 100,000 | 0.312 ± 0.004 | 0.165 ± 0.004 | 1.90× |
| Sort with limit | 100,000 | 16.415 ± 0.243 | 3.024 ± 0.076 | 5.43× |
| Top 3 per team | 100,000 | 42.223 ± 0.314 | 3.390 ± 0.165 | 12.45× |
| Filtered aggregate | 100,000 | 27.134 ± 0.508 | 4.395 ± 0.173 | 6.17× |
| Date bucketing | 100,000 | 16.030 ± 0.360 | 2.117 ± 0.078 | 7.57× |
| JSON extraction | 100,000 | 20.452 ± 0.223 | 2.576 ± 0.043 | 7.94× |
| Bulk append | 100,000 | 0.642 ± 0.005 | 0.332 ± 0.010 | 1.94× |
| Small commits | 100,000 | 0.063 ± 0.004 | 0.049 ± 0.003 | 1.29× |
| Indexed update commit | 100,000 | 0.215 ± 0.006 | 0.095 ± 0.004 | 2.26× |
| Range delete commit | 100,000 | 0.155 ± 0.009 | 0.118 ± 0.003 | 1.31× |
| Update and delete rollback | 100,000 | 0.069 ± 0.001 | 0.050 ± 0.002 | 1.39× |
