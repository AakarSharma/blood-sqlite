# Complete suite with full flushes requested on macOS

Blood had a lower median in **157 of 157 cases**. This is a separate run from the [default comparison](../upstream-m4-pro.md). Each file-backed SQLite connection runs [`PRAGMA fullfsync=ON`](https://sqlite.org/pragma.html#pragma_fullfsync) via `-cmd`, including that startup cost in the measurement. Blood keeps its default synced replacement. All in-memory commands stay unchanged. Each timing was collected again, including reads and in-memory workloads. The two commit protocols provide different recovery guarantees.

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `49330a482b7b` with a clean working tree.

## CLI wall time

SQLite CLI 3.55.0 (`34fc8403d2db`) and Blood SQLite (`1abd4f855ec2`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.271 ± 0.056 | 2.068 ± 0.064 | 1.10× |
| Memory bulk insert | 1,000 | 2.862 ± 0.057 | 2.474 ± 0.024 | 1.16× |
| File bulk create | 1,000 | 15.092 ± 0.752 | 11.036 ± 0.201 | 1.37× |
| File bulk append | 1,000 | 14.132 ± 0.605 | 10.330 ± 0.535 | 1.37× |
| File small commits | 1,000 | 49.993 ± 0.539 | 35.356 ± 0.774 | 1.41× |
| File indexed update commit | 1,000 | 14.679 ± 0.198 | 10.661 ± 0.242 | 1.38× |
| File range delete commit | 1,000 | 14.438 ± 0.476 | 10.480 ± 0.225 | 1.38× |
| File update and delete rollback | 1,000 | 2.808 ± 0.044 | 2.433 ± 0.052 | 1.15× |
| File key hits and misses | 1,000 | 4.283 ± 0.094 | 2.745 ± 0.058 | 1.56× |
| File secondary index | 1,000 | 2.711 ± 0.018 | 2.383 ± 0.086 | 1.14× |
| File primary key ranges | 1,000 | 3.078 ± 0.036 | 2.478 ± 0.037 | 1.24× |
| File aggregate | 1,000 | 2.784 ± 0.038 | 2.371 ± 0.058 | 1.17× |
| File numeric filter | 1,000 | 2.808 ± 0.040 | 2.407 ± 0.061 | 1.17× |
| File text filter | 1,000 | 2.984 ± 0.059 | 2.433 ± 0.081 | 1.23× |
| File group by | 1,000 | 3.111 ± 0.062 | 2.485 ± 0.088 | 1.25× |
| File inner join | 1,000 | 3.114 ± 0.058 | 2.426 ± 0.052 | 1.28× |
| File sort with limit | 1,000 | 2.921 ± 0.059 | 2.434 ± 0.030 | 1.20× |
| File top 3 per team | 1,000 | 2.921 ± 0.074 | 2.363 ± 0.026 | 1.24× |
| File filtered aggregate | 1,000 | 2.667 ± 0.074 | 2.391 ± 0.051 | 1.12× |
| File date bucketing | 1,000 | 2.633 ± 0.019 | 2.343 ± 0.051 | 1.12× |
| File json extraction | 1,000 | 2.674 ± 0.037 | 2.327 ± 0.048 | 1.15× |
| File reopen and key hit | 1,000 | 2.503 ± 0.050 | 2.321 ± 0.056 | 1.08× |
| Memory bulk insert | 5,000 | 4.740 ± 0.077 | 3.570 ± 0.034 | 1.33× |
| File bulk create | 5,000 | 16.845 ± 0.430 | 11.304 ± 0.624 | 1.49× |
| File bulk append | 5,000 | 15.530 ± 0.500 | 11.237 ± 0.259 | 1.38× |
| File small commits | 5,000 | 48.747 ± 0.835 | 33.946 ± 0.800 | 1.44× |
| File indexed update commit | 5,000 | 14.747 ± 0.189 | 11.289 ± 0.607 | 1.31× |
| File range delete commit | 5,000 | 14.430 ± 1.256 | 10.469 ± 0.550 | 1.38× |
| File update and delete rollback | 5,000 | 2.870 ± 0.051 | 2.416 ± 0.083 | 1.19× |
| File key hits and misses | 5,000 | 4.342 ± 0.048 | 2.737 ± 0.083 | 1.59× |
| File secondary index | 5,000 | 3.076 ± 0.029 | 2.502 ± 0.028 | 1.23× |
| File primary key ranges | 5,000 | 3.001 ± 0.037 | 2.475 ± 0.028 | 1.21× |
| File aggregate | 5,000 | 3.631 ± 0.048 | 2.506 ± 0.030 | 1.45× |
| File numeric filter | 5,000 | 3.764 ± 0.035 | 2.620 ± 0.020 | 1.44× |
| File text filter | 5,000 | 4.318 ± 0.052 | 2.781 ± 0.052 | 1.55× |
| File group by | 5,000 | 5.447 ± 0.063 | 2.710 ± 0.054 | 2.01× |
| File inner join | 5,000 | 3.150 ± 0.042 | 2.482 ± 0.050 | 1.27× |
| File sort with limit | 5,000 | 3.591 ± 0.037 | 2.588 ± 0.069 | 1.39× |
| File top 3 per team | 5,000 | 4.312 ± 0.031 | 2.623 ± 0.078 | 1.64× |
| File filtered aggregate | 5,000 | 3.358 ± 0.074 | 2.600 ± 0.042 | 1.29× |
| File date bucketing | 5,000 | 3.118 ± 0.048 | 2.449 ± 0.044 | 1.27× |
| File json extraction | 5,000 | 3.422 ± 0.057 | 2.519 ± 0.055 | 1.36× |
| File reopen and key hit | 5,000 | 2.524 ± 0.060 | 2.336 ± 0.055 | 1.08× |
| Memory bulk insert | 20,000 | 12.085 ± 0.123 | 7.879 ± 0.062 | 1.53× |
| File bulk create | 20,000 | 24.283 ± 0.767 | 16.572 ± 0.593 | 1.47× |
| File bulk append | 20,000 | 16.559 ± 0.497 | 11.450 ± 0.619 | 1.45× |
| File small commits | 20,000 | 47.725 ± 0.994 | 35.253 ± 1.105 | 1.35× |
| File indexed update commit | 20,000 | 15.347 ± 0.487 | 11.340 ± 0.619 | 1.35× |
| File range delete commit | 20,000 | 14.789 ± 0.713 | 11.617 ± 0.193 | 1.27× |
| File update and delete rollback | 20,000 | 3.131 ± 0.049 | 2.550 ± 0.042 | 1.23× |
| File key hits and misses | 20,000 | 4.545 ± 0.118 | 2.865 ± 0.092 | 1.59× |
| File secondary index | 20,000 | 4.201 ± 0.082 | 3.029 ± 0.044 | 1.39× |
| File primary key ranges | 20,000 | 3.118 ± 0.051 | 2.546 ± 0.072 | 1.22× |
| File aggregate | 20,000 | 7.219 ± 0.071 | 3.010 ± 0.063 | 2.40× |
| File numeric filter | 20,000 | 7.603 ± 0.062 | 3.697 ± 0.079 | 2.06× |
| File text filter | 20,000 | 9.899 ± 0.168 | 4.219 ± 0.076 | 2.35× |
| File group by | 20,000 | 17.359 ± 0.228 | 4.395 ± 0.217 | 3.95× |
| File inner join | 20,000 | 3.259 ± 0.064 | 2.594 ± 0.028 | 1.26× |
| File sort with limit | 20,000 | 6.211 ± 0.043 | 3.171 ± 0.087 | 1.96× |
| File top 3 per team | 20,000 | 9.609 ± 0.045 | 3.235 ± 0.036 | 2.97× |
| File filtered aggregate | 20,000 | 6.539 ± 0.041 | 3.159 ± 0.026 | 2.07× |
| File date bucketing | 20,000 | 5.144 ± 0.045 | 2.981 ± 0.071 | 1.73× |
| File json extraction | 20,000 | 6.518 ± 0.039 | 3.390 ± 0.041 | 1.92× |
| File reopen and key hit | 20,000 | 2.533 ± 0.048 | 2.348 ± 0.065 | 1.08× |
| Memory bulk insert | 100,000 | 56.329 ± 0.243 | 31.278 ± 0.171 | 1.80× |
| File bulk create | 100,000 | 77.125 ± 0.816 | 42.685 ± 1.076 | 1.81× |
| File bulk append | 100,000 | 20.666 ± 0.973 | 15.765 ± 0.700 | 1.31× |
| File small commits | 100,000 | 48.953 ± 0.731 | 42.473 ± 1.565 | 1.15× |
| File indexed update commit | 100,000 | 16.912 ± 0.436 | 15.263 ± 0.877 | 1.11× |
| File range delete commit | 100,000 | 16.349 ± 0.527 | 15.192 ± 0.860 | 1.08× |
| File update and delete rollback | 100,000 | 3.911 ± 0.106 | 3.293 ± 0.083 | 1.19× |
| File key hits and misses | 100,000 | 4.991 ± 0.145 | 3.240 ± 0.141 | 1.54× |
| File secondary index | 100,000 | 16.845 ± 0.095 | 5.306 ± 0.113 | 3.17× |
| File primary key ranges | 100,000 | 3.395 ± 0.031 | 2.744 ± 0.052 | 1.24× |
| File aggregate | 100,000 | 28.168 ± 0.107 | 5.663 ± 0.109 | 4.97× |
| File numeric filter | 100,000 | 31.056 ± 0.327 | 9.004 ± 0.222 | 3.45× |
| File text filter | 100,000 | 42.884 ± 0.514 | 11.696 ± 0.161 | 3.67× |
| File group by | 100,000 | 100.960 ± 0.279 | 8.832 ± 0.330 | 11.43× |
| File inner join | 100,000 | 3.671 ± 0.282 | 2.953 ± 0.231 | 1.24× |
| File sort with limit | 100,000 | 21.469 ± 0.153 | 6.156 ± 0.081 | 3.49× |
| File top 3 per team | 100,000 | 45.385 ± 0.256 | 6.003 ± 0.201 | 7.56× |
| File filtered aggregate | 100,000 | 30.613 ± 0.538 | 6.221 ± 0.199 | 4.92× |
| File date bucketing | 100,000 | 19.982 ± 0.376 | 5.469 ± 0.205 | 3.65× |
| File json extraction | 100,000 | 23.382 ± 0.167 | 7.447 ± 0.027 | 3.14× |
| File reopen and key hit | 100,000 | 2.808 ± 0.037 | 2.673 ± 0.049 | 1.05× |

## Steady-state SQL time

SQLite library 3.55.0 (`a5b51c3813d5`) and Blood SQLite (`1abd4f855ec2`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.324 ± 0.002 | 0.263 ± 0.002 | 1.23× |
| Secondary index | 1,000 | 0.080 ± 0.001 | 0.051 ± 0.001 | 1.57× |
| Primary key ranges | 1,000 | 0.216 ± 0.002 | 0.116 ± 0.001 | 1.87× |
| Aggregate | 1,000 | 0.232 ± 0.004 | 0.037 ± 0.001 | 6.23× |
| Numeric filter | 1,000 | 0.246 ± 0.002 | 0.060 ± 0.002 | 4.08× |
| Text filter | 1,000 | 0.371 ± 0.004 | 0.087 ± 0.003 | 4.29× |
| Group by | 1,000 | 0.563 ± 0.004 | 0.119 ± 0.002 | 4.74× |
| Inner join | 1,000 | 0.280 ± 0.001 | 0.135 ± 0.002 | 2.07× |
| Sort with limit | 1,000 | 0.331 ± 0.002 | 0.089 ± 0.001 | 3.71× |
| Top 3 per team | 1,000 | 0.338 ± 0.002 | 0.060 ± 0.002 | 5.63× |
| Filtered aggregate | 1,000 | 0.173 ± 0.002 | 0.048 ± 0.002 | 3.57× |
| Date bucketing | 1,000 | 0.128 ± 0.002 | 0.029 ± 0.002 | 4.45× |
| JSON extraction | 1,000 | 0.200 ± 0.003 | 0.032 ± 0.002 | 6.21× |
| Bulk append | 1,000 | 0.140 ± 0.001 | 0.053 ± 0.001 | 2.63× |
| Small commits | 1,000 | 0.037 ± 0.000 | 0.028 ± 0.001 | 1.31× |
| Indexed update commit | 1,000 | 0.071 ± 0.002 | 0.034 ± 0.002 | 2.10× |
| Range delete commit | 1,000 | 0.042 ± 0.001 | 0.022 ± 0.002 | 1.85× |
| Update and delete rollback | 1,000 | 0.041 ± 0.000 | 0.030 ± 0.002 | 1.38× |
| Key hits and misses | 5,000 | 0.338 ± 0.008 | 0.261 ± 0.002 | 1.29× |
| Secondary index | 5,000 | 0.263 ± 0.006 | 0.081 ± 0.002 | 3.23× |
| Primary key ranges | 5,000 | 0.225 ± 0.006 | 0.114 ± 0.002 | 1.97× |
| Aggregate | 5,000 | 1.128 ± 0.017 | 0.092 ± 0.002 | 12.30× |
| Numeric filter | 5,000 | 1.208 ± 0.015 | 0.173 ± 0.003 | 6.97× |
| Text filter | 5,000 | 1.788 ± 0.019 | 0.294 ± 0.001 | 6.07× |
| Group by | 5,000 | 2.912 ± 0.030 | 0.310 ± 0.005 | 9.40× |
| Inner join | 5,000 | 0.287 ± 0.006 | 0.134 ± 0.002 | 2.15× |
| Sort with limit | 5,000 | 1.017 ± 0.003 | 0.157 ± 0.002 | 6.47× |
| Top 3 per team | 5,000 | 1.657 ± 0.011 | 0.117 ± 0.004 | 14.17× |
| Filtered aggregate | 5,000 | 0.829 ± 0.009 | 0.100 ± 0.001 | 8.31× |
| Date bucketing | 5,000 | 0.600 ± 0.009 | 0.061 ± 0.003 | 9.85× |
| JSON extraction | 5,000 | 0.986 ± 0.007 | 0.103 ± 0.003 | 9.58× |
| Bulk append | 5,000 | 0.173 ± 0.004 | 0.046 ± 0.003 | 3.74× |
| Small commits | 5,000 | 0.048 ± 0.003 | 0.029 ± 0.002 | 1.64× |
| Indexed update commit | 5,000 | 0.141 ± 0.003 | 0.048 ± 0.002 | 2.95× |
| Range delete commit | 5,000 | 0.077 ± 0.003 | 0.027 ± 0.002 | 2.84× |
| Update and delete rollback | 5,000 | 0.046 ± 0.002 | 0.030 ± 0.003 | 1.55× |
| Key hits and misses | 20,000 | 0.363 ± 0.007 | 0.267 ± 0.002 | 1.36× |
| Secondary index | 20,000 | 1.012 ± 0.008 | 0.235 ± 0.003 | 4.31× |
| Primary key ranges | 20,000 | 0.246 ± 0.005 | 0.117 ± 0.003 | 2.10× |
| Aggregate | 20,000 | 4.564 ± 0.067 | 0.332 ± 0.006 | 13.75× |
| Numeric filter | 20,000 | 4.848 ± 0.021 | 0.631 ± 0.012 | 7.69× |
| Text filter | 20,000 | 7.271 ± 0.071 | 1.178 ± 0.015 | 6.17× |
| Group by | 20,000 | 14.059 ± 0.120 | 1.246 ± 0.072 | 11.28× |
| Inner join | 20,000 | 0.313 ± 0.005 | 0.145 ± 0.004 | 2.16× |
| Sort with limit | 20,000 | 3.372 ± 0.026 | 0.368 ± 0.012 | 9.15× |
| Top 3 per team | 20,000 | 6.884 ± 0.028 | 0.357 ± 0.004 | 19.26× |
| Filtered aggregate | 20,000 | 3.868 ± 0.015 | 0.322 ± 0.007 | 12.01× |
| Date bucketing | 20,000 | 2.454 ± 0.017 | 0.213 ± 0.004 | 11.53× |
| JSON extraction | 20,000 | 4.003 ± 0.059 | 0.392 ± 0.009 | 10.20× |
| Bulk append | 20,000 | 0.272 ± 0.004 | 0.051 ± 0.004 | 5.27× |
| Small commits | 20,000 | 0.059 ± 0.003 | 0.034 ± 0.003 | 1.73× |
| Indexed update commit | 20,000 | 0.169 ± 0.006 | 0.059 ± 0.004 | 2.85× |
| Range delete commit | 20,000 | 0.112 ± 0.004 | 0.047 ± 0.005 | 2.37× |
| Update and delete rollback | 20,000 | 0.058 ± 0.001 | 0.039 ± 0.003 | 1.49× |
| Key hits and misses | 100,000 | 0.360 ± 0.010 | 0.328 ± 0.005 | 1.10× |
| Secondary index | 100,000 | 5.210 ± 0.059 | 2.158 ± 0.028 | 2.41× |
| Primary key ranges | 100,000 | 0.245 ± 0.004 | 0.142 ± 0.004 | 1.73× |
| Aggregate | 100,000 | 23.503 ± 0.350 | 4.214 ± 0.052 | 5.58× |
| Numeric filter | 100,000 | 24.745 ± 0.180 | 5.849 ± 0.062 | 4.23× |
| Text filter | 100,000 | 37.105 ± 0.272 | 11.181 ± 0.069 | 3.32× |
| Group by | 100,000 | 99.064 ± 3.955 | 10.518 ± 0.281 | 9.42× |
| Inner join | 100,000 | 0.308 ± 0.005 | 0.156 ± 0.006 | 1.97× |
| Sort with limit | 100,000 | 16.070 ± 0.301 | 2.862 ± 0.017 | 5.61× |
| Top 3 per team | 100,000 | 41.971 ± 0.162 | 3.094 ± 0.177 | 13.57× |
| Filtered aggregate | 100,000 | 26.439 ± 0.224 | 3.426 ± 0.068 | 7.72× |
| Date bucketing | 100,000 | 16.045 ± 0.396 | 1.892 ± 0.028 | 8.48× |
| JSON extraction | 100,000 | 20.366 ± 0.281 | 2.754 ± 0.110 | 7.39× |
| Bulk append | 100,000 | 0.638 ± 0.004 | 0.348 ± 0.002 | 1.84× |
| Small commits | 100,000 | 0.060 ± 0.004 | 0.046 ± 0.002 | 1.31× |
| Indexed update commit | 100,000 | 0.214 ± 0.005 | 0.092 ± 0.002 | 2.33× |
| Range delete commit | 100,000 | 0.157 ± 0.003 | 0.116 ± 0.004 | 1.35× |
| Update and delete rollback | 100,000 | 0.066 ± 0.002 | 0.048 ± 0.002 | 1.38× |
