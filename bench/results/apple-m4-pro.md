# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `1a2363ad1717` with a clean working tree.

## CLI wall time

SQLite CLI 3.51.0 (`96f2e9df7e30`) and Blood SQLite (`4c5b47b03471`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.531 ± 0.054 | 2.003 ± 0.049 | 1.26× |
| Memory bulk insert | 1,000 | 3.365 ± 0.172 | 2.703 ± 0.057 | 1.24× |
| File bulk create | 1,000 | 3.577 ± 0.092 | 10.446 ± 0.437 | 0.34× |
| File bulk append | 1,000 | 3.362 ± 0.101 | 10.499 ± 0.848 | 0.32× |
| File small commits | 1,000 | 4.491 ± 0.284 | 32.466 ± 1.116 | 0.14× |
| File indexed update commit | 1,000 | 3.177 ± 0.136 | 10.049 ± 0.391 | 0.32× |
| File range delete commit | 1,000 | 3.138 ± 0.071 | 10.571 ± 0.335 | 0.30× |
| File update and delete rollback | 1,000 | 2.926 ± 0.044 | 2.411 ± 0.044 | 1.21× |
| File key hits and misses | 1,000 | 4.775 ± 0.128 | 2.654 ± 0.034 | 1.80× |
| File secondary index | 1,000 | 2.953 ± 0.099 | 2.288 ± 0.020 | 1.29× |
| File primary key ranges | 1,000 | 3.881 ± 0.555 | 2.660 ± 0.073 | 1.46× |
| File aggregate | 1,000 | 3.303 ± 0.224 | 2.709 ± 0.058 | 1.22× |
| File numeric filter | 1,000 | 3.111 ± 0.156 | 2.769 ± 0.060 | 1.12× |
| File text filter | 1,000 | 3.220 ± 0.061 | 3.002 ± 0.054 | 1.07× |
| File group by | 1,000 | 3.449 ± 0.067 | 2.807 ± 0.041 | 1.23× |
| File inner join | 1,000 | 3.321 ± 0.067 | 2.602 ± 0.095 | 1.28× |
| File sort with limit | 1,000 | 3.326 ± 0.180 | 2.706 ± 0.078 | 1.23× |
| File reopen and key hit | 1,000 | 2.701 ± 0.105 | 2.212 ± 0.055 | 1.22× |
| Memory bulk insert | 5,000 | 5.694 ± 0.315 | 5.299 ± 0.107 | 1.07× |
| File bulk create | 5,000 | 5.805 ± 0.067 | 13.360 ± 0.180 | 0.43× |
| File bulk append | 5,000 | 3.310 ± 0.069 | 11.763 ± 0.708 | 0.28× |
| File small commits | 5,000 | 4.337 ± 0.122 | 34.821 ± 1.217 | 0.12× |
| File indexed update commit | 5,000 | 3.278 ± 0.043 | 12.034 ± 0.280 | 0.27× |
| File range delete commit | 5,000 | 3.206 ± 0.044 | 11.310 ± 0.139 | 0.28× |
| File update and delete rollback | 5,000 | 3.095 ± 0.077 | 3.267 ± 0.098 | 0.95× |
| File key hits and misses | 5,000 | 4.908 ± 0.157 | 2.741 ± 0.032 | 1.79× |
| File secondary index | 5,000 | 3.329 ± 0.146 | 2.725 ± 0.042 | 1.22× |
| File primary key ranges | 5,000 | 3.986 ± 0.441 | 2.796 ± 0.217 | 1.43× |
| File aggregate | 5,000 | 4.209 ± 0.126 | 4.391 ± 0.049 | 0.96× |
| File numeric filter | 5,000 | 4.326 ± 0.275 | 5.237 ± 0.092 | 0.83× |
| File text filter | 5,000 | 4.977 ± 0.209 | 6.582 ± 0.074 | 0.76× |
| File group by | 5,000 | 6.125 ± 0.272 | 5.413 ± 0.101 | 1.13× |
| File inner join | 5,000 | 3.308 ± 0.069 | 2.689 ± 0.052 | 1.23× |
| File sort with limit | 5,000 | 4.113 ± 0.129 | 3.692 ± 0.037 | 1.11× |
| File reopen and key hit | 5,000 | 2.668 ± 0.095 | 2.198 ± 0.058 | 1.21× |
| Memory bulk insert | 20,000 | 14.377 ± 0.345 | 15.562 ± 0.071 | 0.92× |
| File bulk create | 20,000 | 14.721 ± 0.420 | 25.294 ± 0.187 | 0.58× |
| File bulk append | 20,000 | 5.649 ± 0.253 | 15.731 ± 0.696 | 0.36× |
| File small commits | 20,000 | 4.624 ± 0.502 | 43.471 ± 0.821 | 0.11× |
| File indexed update commit | 20,000 | 4.000 ± 0.229 | 15.276 ± 0.418 | 0.26× |
| File range delete commit | 20,000 | 3.753 ± 0.260 | 15.554 ± 0.716 | 0.24× |
| File update and delete rollback | 20,000 | 3.487 ± 0.405 | 6.209 ± 0.054 | 0.56× |
| File key hits and misses | 20,000 | 5.237 ± 0.139 | 2.944 ± 0.071 | 1.78× |
| File secondary index | 20,000 | 4.773 ± 0.133 | 4.209 ± 0.042 | 1.13× |
| File primary key ranges | 20,000 | 3.559 ± 0.167 | 2.803 ± 0.058 | 1.27× |
| File aggregate | 20,000 | 8.935 ± 0.318 | 11.224 ± 0.062 | 0.80× |
| File numeric filter | 20,000 | 8.646 ± 0.364 | 14.610 ± 0.068 | 0.59× |
| File text filter | 20,000 | 11.990 ± 0.603 | 20.815 ± 0.526 | 0.58× |
| File group by | 20,000 | 18.576 ± 0.181 | 15.688 ± 0.189 | 1.18× |
| File inner join | 20,000 | 3.607 ± 0.104 | 2.814 ± 0.019 | 1.28× |
| File sort with limit | 20,000 | 7.585 ± 0.432 | 7.918 ± 0.121 | 0.96× |
| File reopen and key hit | 20,000 | 2.833 ± 0.045 | 2.340 ± 0.027 | 1.21× |
| Memory bulk insert | 100,000 | 64.989 ± 0.188 | 76.910 ± 0.751 | 0.85× |
| File bulk create | 100,000 | 65.651 ± 0.750 | 91.024 ± 0.795 | 0.72× |
| File bulk append | 100,000 | 9.793 ± 1.402 | 44.321 ± 0.930 | 0.22× |
| File small commits | 100,000 | 5.536 ± 0.282 | 92.643 ± 2.113 | 0.06× |
| File indexed update commit | 100,000 | 5.414 ± 0.260 | 42.998 ± 0.605 | 0.13× |
| File range delete commit | 100,000 | 5.471 ± 0.063 | 43.236 ± 0.424 | 0.13× |
| File update and delete rollback | 100,000 | 4.614 ± 0.092 | 26.225 ± 0.348 | 0.18× |
| File key hits and misses | 100,000 | 5.897 ± 0.276 | 3.340 ± 0.092 | 1.77× |
| File secondary index | 100,000 | 12.896 ± 0.305 | 12.546 ± 0.124 | 1.03× |
| File primary key ranges | 100,000 | 3.907 ± 0.324 | 3.287 ± 0.061 | 1.19× |
| File aggregate | 100,000 | 34.211 ± 0.487 | 61.781 ± 0.939 | 0.55× |
| File numeric filter | 100,000 | 32.018 ± 0.754 | 72.487 ± 0.476 | 0.44× |
| File text filter | 100,000 | 47.490 ± 0.833 | 115.398 ± 3.786 | 0.41× |
| File group by | 100,000 | 92.379 ± 0.576 | 77.269 ± 0.965 | 1.20× |
| File inner join | 100,000 | 3.976 ± 0.268 | 3.290 ± 0.054 | 1.21× |
| File sort with limit | 100,000 | 22.915 ± 0.274 | 35.311 ± 0.243 | 0.65× |
| File reopen and key hit | 100,000 | 3.232 ± 0.260 | 2.740 ± 0.042 | 1.18× |

## Steady-state SQL time

SQLite library 3.51.0 (`effafafbeea4`) and Blood SQLite (`4c5b47b03471`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.414 ± 0.004 | 0.278 ± 0.002 | 1.49× |
| Secondary index | 1,000 | 0.081 ± 0.004 | 0.053 ± 0.001 | 1.51× |
| Primary key ranges | 1,000 | 0.175 ± 0.004 | 0.210 ± 0.002 | 0.83× |
| Aggregate | 1,000 | 0.257 ± 0.003 | 0.267 ± 0.004 | 0.96× |
| Numeric filter | 1,000 | 0.266 ± 0.002 | 0.435 ± 0.002 | 0.61× |
| Text filter | 1,000 | 0.385 ± 0.004 | 0.702 ± 0.006 | 0.55× |
| Group by | 1,000 | 0.602 ± 0.009 | 0.499 ± 0.006 | 1.21× |
| Inner join | 1,000 | 0.242 ± 0.004 | 0.302 ± 0.001 | 0.80× |
| Sort with limit | 1,000 | 0.360 ± 0.007 | 0.268 ± 0.001 | 1.35× |
| Bulk append | 1,000 | 0.136 ± 0.003 | 0.133 ± 0.001 | 1.02× |
| Small commits | 1,000 | 0.034 ± 0.003 | 0.028 ± 0.001 | 1.21× |
| Indexed update commit | 1,000 | 0.075 ± 0.001 | 0.043 ± 0.003 | 1.76× |
| Range delete commit | 1,000 | 0.040 ± 0.001 | 0.032 ± 0.002 | 1.24× |
| Update and delete rollback | 1,000 | 0.035 ± 0.002 | 0.045 ± 0.003 | 0.76× |
| Key hits and misses | 5,000 | 0.416 ± 0.001 | 0.291 ± 0.006 | 1.43× |
| Secondary index | 5,000 | 0.242 ± 0.003 | 0.160 ± 0.002 | 1.52× |
| Primary key ranges | 5,000 | 0.186 ± 0.002 | 0.219 ± 0.007 | 0.85× |
| Aggregate | 5,000 | 1.283 ± 0.034 | 1.361 ± 0.012 | 0.94× |
| Numeric filter | 5,000 | 1.294 ± 0.018 | 2.181 ± 0.016 | 0.59× |
| Text filter | 5,000 | 1.845 ± 0.020 | 3.647 ± 0.020 | 0.51× |
| Group by | 5,000 | 3.100 ± 0.033 | 2.385 ± 0.059 | 1.30× |
| Inner join | 5,000 | 0.245 ± 0.006 | 0.310 ± 0.007 | 0.79× |
| Sort with limit | 5,000 | 1.111 ± 0.009 | 0.664 ± 0.014 | 1.67× |
| Bulk append | 5,000 | 0.162 ± 0.002 | 0.172 ± 0.002 | 0.94× |
| Small commits | 5,000 | 0.045 ± 0.003 | 0.057 ± 0.003 | 0.79× |
| Indexed update commit | 5,000 | 0.133 ± 0.006 | 0.078 ± 0.003 | 1.69× |
| Range delete commit | 5,000 | 0.069 ± 0.005 | 0.060 ± 0.001 | 1.14× |
| Update and delete rollback | 5,000 | 0.037 ± 0.002 | 0.077 ± 0.001 | 0.49× |
| Key hits and misses | 20,000 | 0.463 ± 0.004 | 0.315 ± 0.006 | 1.47× |
| Secondary index | 20,000 | 0.961 ± 0.004 | 0.675 ± 0.004 | 1.42× |
| Primary key ranges | 20,000 | 0.198 ± 0.005 | 0.232 ± 0.007 | 0.85× |
| Aggregate | 20,000 | 5.101 ± 0.051 | 5.555 ± 0.052 | 0.92× |
| Numeric filter | 20,000 | 5.357 ± 0.064 | 8.985 ± 0.088 | 0.60× |
| Text filter | 20,000 | 7.586 ± 0.015 | 14.868 ± 0.104 | 0.51× |
| Group by | 20,000 | 14.543 ± 0.062 | 9.912 ± 0.199 | 1.47× |
| Inner join | 20,000 | 0.262 ± 0.009 | 0.326 ± 0.004 | 0.80× |
| Sort with limit | 20,000 | 3.743 ± 0.048 | 1.957 ± 0.008 | 1.91× |
| Bulk append | 20,000 | 0.260 ± 0.006 | 0.327 ± 0.010 | 0.80× |
| Small commits | 20,000 | 0.052 ± 0.003 | 0.144 ± 0.003 | 0.36× |
| Indexed update commit | 20,000 | 0.159 ± 0.005 | 0.140 ± 0.004 | 1.14× |
| Range delete commit | 20,000 | 0.097 ± 0.004 | 0.184 ± 0.004 | 0.53× |
| Update and delete rollback | 20,000 | 0.048 ± 0.004 | 0.248 ± 0.006 | 0.19× |
| Key hits and misses | 100,000 | 0.490 ± 0.004 | 0.422 ± 0.007 | 1.16× |
| Secondary index | 100,000 | 5.137 ± 0.053 | 6.292 ± 0.164 | 0.82× |
| Primary key ranges | 100,000 | 0.198 ± 0.002 | 0.259 ± 0.008 | 0.77× |
| Aggregate | 100,000 | 25.680 ± 0.113 | 35.016 ± 0.858 | 0.73× |
| Numeric filter | 100,000 | 26.884 ± 0.249 | 45.846 ± 0.906 | 0.59× |
| Text filter | 100,000 | 38.647 ± 0.283 | 86.426 ± 2.369 | 0.45× |
| Group by | 100,000 | 84.981 ± 0.281 | 50.925 ± 0.867 | 1.67× |
| Inner join | 100,000 | 0.268 ± 0.004 | 0.341 ± 0.005 | 0.79× |
| Sort with limit | 100,000 | 17.748 ± 0.298 | 10.360 ± 0.475 | 1.71× |
| Bulk append | 100,000 | 0.614 ± 0.004 | 1.280 ± 0.016 | 0.48× |
| Small commits | 100,000 | 0.060 ± 0.004 | 0.640 ± 0.006 | 0.09× |
| Indexed update commit | 100,000 | 0.215 ± 0.006 | 0.514 ± 0.004 | 0.42× |
| Range delete commit | 100,000 | 0.141 ± 0.003 | 0.866 ± 0.003 | 0.16× |
| Update and delete rollback | 100,000 | 0.061 ± 0.004 | 1.483 ± 0.013 | 0.04× |
