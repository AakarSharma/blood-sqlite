# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fe9dd531e307` with a clean working tree.

## CLI wall time

SQLite CLI 3.55.0 (`34fc8403d2db`) and Blood SQLite (`f4669a401c9a`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.140 ± 0.058 | 2.047 ± 0.044 | 1.05× |
| Memory bulk insert | 1,000 | 3.189 ± 0.180 | 2.610 ± 0.216 | 1.22× |
| File bulk create | 1,000 | 3.381 ± 0.118 | 10.585 ± 0.449 | 0.32× |
| File bulk append | 1,000 | 3.145 ± 0.091 | 10.604 ± 0.355 | 0.30× |
| File small commits | 1,000 | 4.210 ± 0.165 | 33.982 ± 1.292 | 0.12× |
| File indexed update commit | 1,000 | 3.039 ± 0.038 | 10.389 ± 0.351 | 0.29× |
| File range delete commit | 1,000 | 2.831 ± 0.053 | 9.734 ± 0.386 | 0.29× |
| File update and delete rollback | 1,000 | 2.713 ± 0.072 | 2.327 ± 0.039 | 1.17× |
| File key hits and misses | 1,000 | 4.663 ± 0.061 | 2.909 ± 0.058 | 1.60× |
| File secondary index | 1,000 | 3.253 ± 0.135 | 2.715 ± 0.136 | 1.20× |
| File primary key ranges | 1,000 | 3.371 ± 0.134 | 2.720 ± 0.177 | 1.24× |
| File aggregate | 1,000 | 2.904 ± 0.011 | 2.460 ± 0.046 | 1.18× |
| File numeric filter | 1,000 | 2.994 ± 0.016 | 2.520 ± 0.038 | 1.19× |
| File text filter | 1,000 | 3.086 ± 0.072 | 2.491 ± 0.082 | 1.24× |
| File group by | 1,000 | 3.147 ± 0.064 | 2.489 ± 0.085 | 1.26× |
| File inner join | 1,000 | 3.154 ± 0.146 | 2.337 ± 0.053 | 1.35× |
| File sort with limit | 1,000 | 2.952 ± 0.062 | 2.456 ± 0.051 | 1.20× |
| File top 3 per team | 1,000 | 2.912 ± 0.047 | 2.366 ± 0.074 | 1.23× |
| File filtered aggregate | 1,000 | 2.713 ± 0.071 | 2.455 ± 0.085 | 1.10× |
| File date bucketing | 1,000 | 2.539 ± 0.027 | 2.284 ± 0.049 | 1.11× |
| File json extraction | 1,000 | 2.621 ± 0.055 | 2.273 ± 0.047 | 1.15× |
| File reopen and key hit | 1,000 | 2.412 ± 0.034 | 2.211 ± 0.045 | 1.09× |
| Memory bulk insert | 5,000 | 4.657 ± 0.039 | 3.441 ± 0.055 | 1.35× |
| File bulk create | 5,000 | 5.124 ± 0.067 | 11.768 ± 0.341 | 0.44× |
| File bulk append | 5,000 | 3.233 ± 0.041 | 10.476 ± 0.896 | 0.31× |
| File small commits | 5,000 | 4.304 ± 0.121 | 32.945 ± 0.850 | 0.13× |
| File indexed update commit | 5,000 | 3.329 ± 0.299 | 10.188 ± 0.638 | 0.33× |
| File range delete commit | 5,000 | 3.383 ± 0.229 | 10.923 ± 0.783 | 0.31× |
| File update and delete rollback | 5,000 | 2.797 ± 0.086 | 2.473 ± 0.061 | 1.13× |
| File key hits and misses | 5,000 | 4.470 ± 0.107 | 2.741 ± 0.038 | 1.63× |
| File secondary index | 5,000 | 2.989 ± 0.039 | 2.451 ± 0.060 | 1.22× |
| File primary key ranges | 5,000 | 2.938 ± 0.017 | 2.356 ± 0.031 | 1.25× |
| File aggregate | 5,000 | 3.587 ± 0.045 | 2.360 ± 0.026 | 1.52× |
| File numeric filter | 5,000 | 3.710 ± 0.056 | 2.619 ± 0.052 | 1.42× |
| File text filter | 5,000 | 4.261 ± 0.046 | 2.734 ± 0.024 | 1.56× |
| File group by | 5,000 | 5.451 ± 0.036 | 2.594 ± 0.028 | 2.10× |
| File inner join | 5,000 | 2.969 ± 0.051 | 2.343 ± 0.022 | 1.27× |
| File sort with limit | 5,000 | 3.572 ± 0.062 | 2.534 ± 0.035 | 1.41× |
| File top 3 per team | 5,000 | 4.102 ± 0.034 | 2.439 ± 0.028 | 1.68× |
| File filtered aggregate | 5,000 | 3.265 ± 0.028 | 2.406 ± 0.040 | 1.36× |
| File date bucketing | 5,000 | 3.127 ± 0.059 | 2.425 ± 0.083 | 1.29× |
| File json extraction | 5,000 | 3.435 ± 0.021 | 2.489 ± 0.056 | 1.38× |
| File reopen and key hit | 5,000 | 2.365 ± 0.018 | 2.152 ± 0.039 | 1.10× |
| Memory bulk insert | 20,000 | 12.173 ± 0.116 | 7.814 ± 0.055 | 1.56× |
| File bulk create | 20,000 | 12.706 ± 0.116 | 15.808 ± 0.289 | 0.80× |
| File bulk append | 20,000 | 3.849 ± 0.039 | 10.954 ± 0.441 | 0.35× |
| File small commits | 20,000 | 4.179 ± 0.204 | 33.791 ± 0.750 | 0.12× |
| File indexed update commit | 20,000 | 3.411 ± 0.061 | 10.672 ± 0.593 | 0.32× |
| File range delete commit | 20,000 | 3.236 ± 0.076 | 11.148 ± 0.826 | 0.29× |
| File update and delete rollback | 20,000 | 2.888 ± 0.050 | 2.882 ± 0.022 | 1.00× |
| File key hits and misses | 20,000 | 4.315 ± 0.052 | 2.711 ± 0.037 | 1.59× |
| File secondary index | 20,000 | 4.057 ± 0.020 | 2.858 ± 0.069 | 1.42× |
| File primary key ranges | 20,000 | 2.991 ± 0.032 | 2.430 ± 0.047 | 1.23× |
| File aggregate | 20,000 | 7.174 ± 0.069 | 2.947 ± 0.045 | 2.43× |
| File numeric filter | 20,000 | 7.551 ± 0.062 | 3.630 ± 0.042 | 2.08× |
| File text filter | 20,000 | 9.914 ± 0.062 | 4.081 ± 0.027 | 2.43× |
| File group by | 20,000 | 16.441 ± 0.078 | 3.587 ± 0.038 | 4.58× |
| File inner join | 20,000 | 3.049 ± 0.013 | 2.421 ± 0.022 | 1.26× |
| File sort with limit | 20,000 | 6.134 ± 0.070 | 3.367 ± 0.029 | 1.82× |
| File top 3 per team | 20,000 | 9.507 ± 0.070 | 3.071 ± 0.058 | 3.10× |
| File filtered aggregate | 20,000 | 6.488 ± 0.051 | 3.072 ± 0.051 | 2.11× |
| File date bucketing | 20,000 | 5.057 ± 0.071 | 2.892 ± 0.040 | 1.75× |
| File json extraction | 20,000 | 6.577 ± 0.080 | 3.418 ± 0.030 | 1.92× |
| File reopen and key hit | 20,000 | 2.441 ± 0.041 | 2.274 ± 0.035 | 1.07× |
| Memory bulk insert | 100,000 | 57.061 ± 0.166 | 31.835 ± 0.093 | 1.79× |
| File bulk create | 100,000 | 58.115 ± 0.225 | 43.613 ± 0.378 | 1.33× |
| File bulk append | 100,000 | 6.898 ± 0.097 | 15.925 ± 0.151 | 0.43× |
| File small commits | 100,000 | 4.551 ± 0.177 | 40.425 ± 0.540 | 0.11× |
| File indexed update commit | 100,000 | 4.667 ± 0.109 | 15.799 ± 0.487 | 0.30× |
| File range delete commit | 100,000 | 4.692 ± 0.154 | 15.136 ± 0.453 | 0.31× |
| File update and delete rollback | 100,000 | 3.623 ± 0.111 | 5.400 ± 0.087 | 0.67× |
| File key hits and misses | 100,000 | 4.688 ± 0.065 | 3.021 ± 0.048 | 1.55× |
| File secondary index | 100,000 | 16.797 ± 0.103 | 5.208 ± 0.104 | 3.23× |
| File primary key ranges | 100,000 | 3.278 ± 0.107 | 2.675 ± 0.056 | 1.23× |
| File aggregate | 100,000 | 28.384 ± 0.232 | 5.930 ± 0.094 | 4.79× |
| File numeric filter | 100,000 | 31.097 ± 0.144 | 9.160 ± 0.079 | 3.40× |
| File text filter | 100,000 | 42.903 ± 0.225 | 11.941 ± 0.129 | 3.59× |
| File group by | 100,000 | 100.614 ± 0.414 | 9.139 ± 0.325 | 11.01× |
| File inner join | 100,000 | 3.336 ± 0.062 | 2.576 ± 0.032 | 1.29× |
| File sort with limit | 100,000 | 21.079 ± 0.175 | 7.494 ± 0.122 | 2.81× |
| File top 3 per team | 100,000 | 45.987 ± 0.292 | 6.549 ± 0.206 | 7.02× |
| File filtered aggregate | 100,000 | 32.053 ± 0.368 | 7.158 ± 0.240 | 4.48× |
| File date bucketing | 100,000 | 19.647 ± 0.399 | 5.737 ± 0.026 | 3.42× |
| File json extraction | 100,000 | 23.466 ± 0.227 | 8.274 ± 0.053 | 2.84× |
| File reopen and key hit | 100,000 | 2.725 ± 0.053 | 2.491 ± 0.067 | 1.09× |

## Steady-state SQL time

SQLite library 3.55.0 (`a5b51c3813d5`) and Blood SQLite (`f4669a401c9a`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.324 ± 0.003 | 0.267 ± 0.002 | 1.21× |
| Secondary index | 1,000 | 0.081 ± 0.001 | 0.049 ± 0.001 | 1.64× |
| Primary key ranges | 1,000 | 0.220 ± 0.004 | 0.115 ± 0.002 | 1.91× |
| Aggregate | 1,000 | 0.233 ± 0.004 | 0.038 ± 0.001 | 6.16× |
| Numeric filter | 1,000 | 0.254 ± 0.004 | 0.060 ± 0.001 | 4.20× |
| Text filter | 1,000 | 0.378 ± 0.012 | 0.085 ± 0.001 | 4.44× |
| Group by | 1,000 | 0.605 ± 0.006 | 0.115 ± 0.001 | 5.28× |
| Inner join | 1,000 | 0.280 ± 0.004 | 0.135 ± 0.002 | 2.07× |
| Sort with limit | 1,000 | 0.339 ± 0.003 | 0.090 ± 0.001 | 3.75× |
| Top 3 per team | 1,000 | 0.344 ± 0.004 | 0.060 ± 0.002 | 5.77× |
| Filtered aggregate | 1,000 | 0.175 ± 0.004 | 0.046 ± 0.001 | 3.84× |
| Date bucketing | 1,000 | 0.128 ± 0.001 | 0.027 ± 0.001 | 4.69× |
| JSON extraction | 1,000 | 0.202 ± 0.002 | 0.033 ± 0.001 | 6.10× |
| Bulk append | 1,000 | 0.140 ± 0.001 | 0.052 ± 0.000 | 2.67× |
| Small commits | 1,000 | 0.036 ± 0.000 | 0.029 ± 0.001 | 1.25× |
| Indexed update commit | 1,000 | 0.070 ± 0.002 | 0.033 ± 0.001 | 2.12× |
| Range delete commit | 1,000 | 0.041 ± 0.000 | 0.021 ± 0.001 | 1.92× |
| Update and delete rollback | 1,000 | 0.041 ± 0.000 | 0.028 ± 0.001 | 1.47× |
| Key hits and misses | 5,000 | 0.353 ± 0.006 | 0.259 ± 0.002 | 1.36× |
| Secondary index | 5,000 | 0.271 ± 0.006 | 0.082 ± 0.001 | 3.30× |
| Primary key ranges | 5,000 | 0.236 ± 0.004 | 0.111 ± 0.001 | 2.13× |
| Aggregate | 5,000 | 1.167 ± 0.018 | 0.092 ± 0.002 | 12.65× |
| Numeric filter | 5,000 | 1.228 ± 0.006 | 0.173 ± 0.003 | 7.11× |
| Text filter | 5,000 | 1.836 ± 0.006 | 0.306 ± 0.009 | 6.01× |
| Group by | 5,000 | 2.953 ± 0.029 | 0.318 ± 0.012 | 9.28× |
| Inner join | 5,000 | 0.300 ± 0.004 | 0.133 ± 0.001 | 2.26× |
| Sort with limit | 5,000 | 1.030 ± 0.003 | 0.161 ± 0.002 | 6.38× |
| Top 3 per team | 5,000 | 1.693 ± 0.015 | 0.118 ± 0.004 | 14.37× |
| Filtered aggregate | 5,000 | 0.855 ± 0.005 | 0.096 ± 0.003 | 8.89× |
| Date bucketing | 5,000 | 0.625 ± 0.009 | 0.064 ± 0.004 | 9.76× |
| JSON extraction | 5,000 | 1.014 ± 0.014 | 0.103 ± 0.002 | 9.81× |
| Bulk append | 5,000 | 0.178 ± 0.005 | 0.044 ± 0.002 | 4.04× |
| Small commits | 5,000 | 0.050 ± 0.002 | 0.030 ± 0.001 | 1.69× |
| Indexed update commit | 5,000 | 0.150 ± 0.002 | 0.048 ± 0.002 | 3.11× |
| Range delete commit | 5,000 | 0.081 ± 0.002 | 0.026 ± 0.001 | 3.17× |
| Update and delete rollback | 5,000 | 0.048 ± 0.004 | 0.031 ± 0.004 | 1.56× |
| Key hits and misses | 20,000 | 0.367 ± 0.006 | 0.274 ± 0.005 | 1.34× |
| Secondary index | 20,000 | 1.044 ± 0.003 | 0.244 ± 0.002 | 4.27× |
| Primary key ranges | 20,000 | 0.244 ± 0.001 | 0.120 ± 0.003 | 2.03× |
| Aggregate | 20,000 | 4.641 ± 0.087 | 0.337 ± 0.006 | 13.76× |
| Numeric filter | 20,000 | 4.932 ± 0.031 | 0.660 ± 0.017 | 7.47× |
| Text filter | 20,000 | 7.365 ± 0.023 | 1.196 ± 0.003 | 6.16× |
| Group by | 20,000 | 14.020 ± 0.124 | 1.136 ± 0.016 | 12.34× |
| Inner join | 20,000 | 0.310 ± 0.002 | 0.144 ± 0.003 | 2.16× |
| Sort with limit | 20,000 | 3.429 ± 0.029 | 0.390 ± 0.008 | 8.79× |
| Top 3 per team | 20,000 | 6.951 ± 0.052 | 0.386 ± 0.008 | 18.03× |
| Filtered aggregate | 20,000 | 3.920 ± 0.015 | 0.340 ± 0.007 | 11.54× |
| Date bucketing | 20,000 | 2.512 ± 0.011 | 0.216 ± 0.006 | 11.63× |
| JSON extraction | 20,000 | 4.059 ± 0.035 | 0.403 ± 0.004 | 10.08× |
| Bulk append | 20,000 | 0.282 ± 0.003 | 0.049 ± 0.002 | 5.79× |
| Small commits | 20,000 | 0.061 ± 0.001 | 0.034 ± 0.004 | 1.80× |
| Indexed update commit | 20,000 | 0.172 ± 0.004 | 0.065 ± 0.001 | 2.63× |
| Range delete commit | 20,000 | 0.112 ± 0.001 | 0.046 ± 0.002 | 2.42× |
| Update and delete rollback | 20,000 | 0.057 ± 0.002 | 0.035 ± 0.001 | 1.60× |
| Key hits and misses | 100,000 | 0.365 ± 0.012 | 0.316 ± 0.004 | 1.16× |
| Secondary index | 100,000 | 5.305 ± 0.010 | 2.166 ± 0.029 | 2.45× |
| Primary key ranges | 100,000 | 0.242 ± 0.007 | 0.147 ± 0.005 | 1.65× |
| Aggregate | 100,000 | 23.778 ± 0.272 | 4.265 ± 0.074 | 5.57× |
| Numeric filter | 100,000 | 24.968 ± 0.178 | 5.765 ± 0.095 | 4.33× |
| Text filter | 100,000 | 37.458 ± 0.297 | 11.023 ± 0.216 | 3.40× |
| Group by | 100,000 | 95.938 ± 0.637 | 10.148 ± 0.074 | 9.45× |
| Inner join | 100,000 | 0.303 ± 0.004 | 0.159 ± 0.005 | 1.91× |
| Sort with limit | 100,000 | 16.346 ± 0.334 | 2.953 ± 0.047 | 5.53× |
| Top 3 per team | 100,000 | 42.358 ± 0.418 | 3.239 ± 0.109 | 13.08× |
| Filtered aggregate | 100,000 | 26.192 ± 0.191 | 3.287 ± 0.086 | 7.97× |
| Date bucketing | 100,000 | 15.979 ± 0.090 | 1.966 ± 0.059 | 8.13× |
| JSON extraction | 100,000 | 20.528 ± 0.116 | 2.411 ± 0.054 | 8.52× |
| Bulk append | 100,000 | 0.642 ± 0.007 | 0.371 ± 0.014 | 1.73× |
| Small commits | 100,000 | 0.064 ± 0.004 | 0.050 ± 0.003 | 1.28× |
| Indexed update commit | 100,000 | 0.219 ± 0.009 | 0.118 ± 0.009 | 1.86× |
| Range delete commit | 100,000 | 0.146 ± 0.004 | 0.136 ± 0.004 | 1.08× |
| Update and delete rollback | 100,000 | 0.069 ± 0.002 | 0.051 ± 0.001 | 1.35× |
