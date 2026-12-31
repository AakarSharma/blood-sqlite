# Complete suite with ordinary fsync requested on macOS

Blood had a lower median in **154 of 157 cases**. This is a separate run from the [default comparison](../upstream-m4-pro.md). SQLite keeps `fullfsync=OFF`. File-backed Blood commands explicitly repeat the default policy with [`--sync fsync`](../../../docs/file-format.md#flush-policy), requesting ordinary `fsync` for files and directory changes. Eligible Blood edits can use a rollback journal. All in-memory commands stay unchanged. Each timing was collected again, including reads and in-memory workloads. The two commit protocols provide different recovery guarantees.

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 20 measured pairs after 4 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fde8ee6fae88` with a clean working tree.

## CLI wall time

SQLite CLI 3.55.0 (`34fc8403d2db`) and Blood SQLite (`4cf689bc80df`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.288 ± 0.073 | 2.217 ± 0.076 | 1.03× |
| Memory bulk insert | 1,000 | 3.009 ± 0.052 | 2.521 ± 0.076 | 1.19× |
| File bulk create | 1,000 | 3.360 ± 0.080 | 2.872 ± 0.067 | 1.17× |
| File bulk append | 1,000 | 3.036 ± 0.105 | 2.810 ± 0.064 | 1.08× |
| File small commits | 1,000 | 3.533 ± 0.108 | 3.211 ± 0.060 | 1.10× |
| File indexed update commit | 1,000 | 3.009 ± 0.080 | 2.810 ± 0.056 | 1.07× |
| File range delete commit | 1,000 | 2.905 ± 0.071 | 2.769 ± 0.044 | 1.05× |
| File update and delete rollback | 1,000 | 2.842 ± 0.080 | 2.423 ± 0.069 | 1.17× |
| File key hits and misses | 1,000 | 4.988 ± 0.258 | 3.212 ± 0.321 | 1.55× |
| File secondary index | 1,000 | 2.744 ± 0.046 | 2.440 ± 0.054 | 1.12× |
| File primary key ranges | 1,000 | 3.352 ± 0.061 | 2.664 ± 0.062 | 1.26× |
| File aggregate | 1,000 | 2.925 ± 0.189 | 2.594 ± 0.089 | 1.13× |
| File numeric filter | 1,000 | 2.865 ± 0.056 | 2.505 ± 0.064 | 1.14× |
| File text filter | 1,000 | 3.022 ± 0.060 | 2.544 ± 0.064 | 1.19× |
| File group by | 1,000 | 3.638 ± 0.297 | 2.898 ± 0.265 | 1.26× |
| File inner join | 1,000 | 3.079 ± 0.054 | 2.481 ± 0.050 | 1.24× |
| File sort with limit | 1,000 | 2.880 ± 0.075 | 2.510 ± 0.086 | 1.15× |
| File top 3 per team | 1,000 | 2.902 ± 0.027 | 2.493 ± 0.043 | 1.16× |
| File filtered aggregate | 1,000 | 2.704 ± 0.069 | 2.475 ± 0.059 | 1.09× |
| File date bucketing | 1,000 | 2.653 ± 0.057 | 2.431 ± 0.046 | 1.09× |
| File json extraction | 1,000 | 2.761 ± 0.066 | 2.471 ± 0.056 | 1.12× |
| File reopen and key hit | 1,000 | 3.064 ± 0.215 | 2.777 ± 0.107 | 1.10× |
| Memory bulk insert | 5,000 | 4.916 ± 0.077 | 3.653 ± 0.071 | 1.35× |
| File bulk create | 5,000 | 5.446 ± 0.145 | 4.124 ± 0.060 | 1.32× |
| File bulk append | 5,000 | 3.387 ± 0.123 | 2.897 ± 0.067 | 1.17× |
| File small commits | 5,000 | 3.783 ± 0.102 | 3.440 ± 0.096 | 1.10× |
| File indexed update commit | 5,000 | 3.295 ± 0.169 | 2.947 ± 0.065 | 1.12× |
| File range delete commit | 5,000 | 3.115 ± 0.122 | 2.974 ± 0.064 | 1.05× |
| File update and delete rollback | 5,000 | 2.941 ± 0.102 | 2.541 ± 0.083 | 1.16× |
| File key hits and misses | 5,000 | 4.362 ± 0.053 | 2.859 ± 0.050 | 1.53× |
| File secondary index | 5,000 | 3.186 ± 0.078 | 2.723 ± 0.060 | 1.17× |
| File primary key ranges | 5,000 | 3.097 ± 0.080 | 2.591 ± 0.088 | 1.20× |
| File aggregate | 5,000 | 3.861 ± 0.118 | 2.773 ± 0.182 | 1.39× |
| File numeric filter | 5,000 | 3.972 ± 0.058 | 2.822 ± 0.078 | 1.41× |
| File text filter | 5,000 | 4.424 ± 0.068 | 2.950 ± 0.038 | 1.50× |
| File group by | 5,000 | 5.577 ± 0.093 | 2.908 ± 0.044 | 1.92× |
| File inner join | 5,000 | 3.250 ± 0.082 | 2.627 ± 0.065 | 1.24× |
| File sort with limit | 5,000 | 3.897 ± 0.044 | 2.868 ± 0.067 | 1.36× |
| File top 3 per team | 5,000 | 4.337 ± 0.082 | 2.720 ± 0.057 | 1.59× |
| File filtered aggregate | 5,000 | 3.518 ± 0.068 | 2.772 ± 0.070 | 1.27× |
| File date bucketing | 5,000 | 3.268 ± 0.075 | 2.667 ± 0.067 | 1.23× |
| File json extraction | 5,000 | 3.597 ± 0.061 | 2.734 ± 0.083 | 1.32× |
| File reopen and key hit | 5,000 | 2.499 ± 0.036 | 2.340 ± 0.055 | 1.07× |
| Memory bulk insert | 20,000 | 12.430 ± 0.110 | 7.779 ± 0.102 | 1.60× |
| File bulk create | 20,000 | 13.057 ± 0.245 | 8.610 ± 0.260 | 1.52× |
| File bulk append | 20,000 | 4.302 ± 0.152 | 3.550 ± 0.075 | 1.21× |
| File small commits | 20,000 | 4.343 ± 0.184 | 4.001 ± 0.180 | 1.09× |
| File indexed update commit | 20,000 | 3.668 ± 0.262 | 3.529 ± 0.107 | 1.04× |
| File range delete commit | 20,000 | 3.576 ± 0.144 | 3.482 ± 0.049 | 1.03× |
| File update and delete rollback | 20,000 | 3.310 ± 0.123 | 2.781 ± 0.121 | 1.19× |
| File key hits and misses | 20,000 | 4.758 ± 0.178 | 3.075 ± 0.084 | 1.55× |
| File secondary index | 20,000 | 4.432 ± 0.089 | 3.221 ± 0.089 | 1.38× |
| File primary key ranges | 20,000 | 3.126 ± 0.085 | 2.607 ± 0.058 | 1.20× |
| File aggregate | 20,000 | 7.525 ± 0.114 | 3.192 ± 0.169 | 2.36× |
| File numeric filter | 20,000 | 7.913 ± 0.053 | 3.828 ± 0.086 | 2.07× |
| File text filter | 20,000 | 10.232 ± 0.143 | 4.539 ± 0.102 | 2.25× |
| File group by | 20,000 | 16.742 ± 0.185 | 4.157 ± 0.108 | 4.03× |
| File inner join | 20,000 | 3.216 ± 0.070 | 2.593 ± 0.043 | 1.24× |
| File sort with limit | 20,000 | 6.212 ± 0.055 | 3.261 ± 0.051 | 1.90× |
| File top 3 per team | 20,000 | 9.771 ± 0.075 | 3.303 ± 0.084 | 2.96× |
| File filtered aggregate | 20,000 | 6.713 ± 0.075 | 3.499 ± 0.134 | 1.92× |
| File date bucketing | 20,000 | 5.193 ± 0.065 | 3.116 ± 0.091 | 1.67× |
| File json extraction | 20,000 | 6.769 ± 0.073 | 3.538 ± 0.109 | 1.91× |
| File reopen and key hit | 20,000 | 2.582 ± 0.074 | 2.451 ± 0.054 | 1.05× |
| Memory bulk insert | 100,000 | 58.111 ± 0.550 | 30.411 ± 0.358 | 1.91× |
| File bulk create | 100,000 | 60.395 ± 0.875 | 32.838 ± 0.275 | 1.84× |
| File bulk append | 100,000 | 7.859 ± 0.391 | 6.055 ± 0.115 | 1.30× |
| File small commits | 100,000 | 5.032 ± 0.321 | 5.610 ± 0.188 | 0.90× |
| File indexed update commit | 100,000 | 5.247 ± 0.200 | 5.825 ± 0.213 | 0.90× |
| File range delete commit | 100,000 | 5.416 ± 0.392 | 5.804 ± 0.168 | 0.93× |
| File update and delete rollback | 100,000 | 3.909 ± 0.148 | 3.378 ± 0.111 | 1.16× |
| File key hits and misses | 100,000 | 4.876 ± 0.118 | 3.280 ± 0.107 | 1.49× |
| File secondary index | 100,000 | 17.832 ± 0.434 | 5.771 ± 0.141 | 3.09× |
| File primary key ranges | 100,000 | 3.592 ± 0.120 | 2.998 ± 0.067 | 1.20× |
| File aggregate | 100,000 | 29.384 ± 0.434 | 6.139 ± 0.199 | 4.79× |
| File numeric filter | 100,000 | 33.167 ± 1.050 | 9.419 ± 0.254 | 3.52× |
| File text filter | 100,000 | 45.129 ± 0.637 | 13.110 ± 0.361 | 3.44× |
| File group by | 100,000 | 110.123 ± 3.610 | 11.007 ± 0.625 | 10.00× |
| File inner join | 100,000 | 3.813 ± 0.243 | 3.091 ± 0.187 | 1.23× |
| File sort with limit | 100,000 | 22.485 ± 0.680 | 6.870 ± 0.329 | 3.27× |
| File top 3 per team | 100,000 | 47.171 ± 0.946 | 6.637 ± 0.189 | 7.11× |
| File filtered aggregate | 100,000 | 31.346 ± 0.900 | 7.116 ± 0.180 | 4.40× |
| File date bucketing | 100,000 | 20.366 ± 0.244 | 6.126 ± 0.120 | 3.32× |
| File json extraction | 100,000 | 23.692 ± 0.268 | 7.802 ± 0.225 | 3.04× |
| File reopen and key hit | 100,000 | 2.838 ± 0.038 | 2.677 ± 0.047 | 1.06× |

## Steady-state SQL time

SQLite library 3.55.0 (`a5b51c3813d5`) and Blood SQLite (`4cf689bc80df`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.326 ± 0.004 | 0.284 ± 0.004 | 1.15× |
| Secondary index | 1,000 | 0.082 ± 0.002 | 0.053 ± 0.003 | 1.53× |
| Primary key ranges | 1,000 | 0.228 ± 0.008 | 0.119 ± 0.004 | 1.92× |
| Aggregate | 1,000 | 0.242 ± 0.005 | 0.044 ± 0.003 | 5.45× |
| Numeric filter | 1,000 | 0.252 ± 0.007 | 0.066 ± 0.004 | 3.79× |
| Text filter | 1,000 | 0.385 ± 0.011 | 0.090 ± 0.003 | 4.25× |
| Group by | 1,000 | 0.606 ± 0.018 | 0.127 ± 0.007 | 4.77× |
| Inner join | 1,000 | 0.281 ± 0.004 | 0.136 ± 0.002 | 2.06× |
| Sort with limit | 1,000 | 0.335 ± 0.003 | 0.092 ± 0.002 | 3.64× |
| Top 3 per team | 1,000 | 0.342 ± 0.004 | 0.063 ± 0.002 | 5.46× |
| Filtered aggregate | 1,000 | 0.174 ± 0.003 | 0.047 ± 0.002 | 3.73× |
| Date bucketing | 1,000 | 0.128 ± 0.001 | 0.027 ± 0.001 | 4.77× |
| JSON extraction | 1,000 | 0.203 ± 0.002 | 0.033 ± 0.001 | 6.12× |
| Bulk append | 1,000 | 0.144 ± 0.004 | 0.048 ± 0.002 | 2.98× |
| Small commits | 1,000 | 0.038 ± 0.002 | 0.029 ± 0.002 | 1.30× |
| Indexed update commit | 1,000 | 0.072 ± 0.002 | 0.033 ± 0.002 | 2.17× |
| Range delete commit | 1,000 | 0.044 ± 0.002 | 0.024 ± 0.003 | 1.80× |
| Update and delete rollback | 1,000 | 0.041 ± 0.001 | 0.032 ± 0.002 | 1.30× |
| Key hits and misses | 5,000 | 0.350 ± 0.005 | 0.283 ± 0.003 | 1.24× |
| Secondary index | 5,000 | 0.273 ± 0.007 | 0.080 ± 0.002 | 3.40× |
| Primary key ranges | 5,000 | 0.234 ± 0.006 | 0.110 ± 0.002 | 2.12× |
| Aggregate | 5,000 | 1.186 ± 0.040 | 0.096 ± 0.005 | 12.35× |
| Numeric filter | 5,000 | 1.236 ± 0.007 | 0.179 ± 0.005 | 6.90× |
| Text filter | 5,000 | 1.873 ± 0.013 | 0.312 ± 0.010 | 6.01× |
| Group by | 5,000 | 2.986 ± 0.021 | 0.324 ± 0.007 | 9.22× |
| Inner join | 5,000 | 0.298 ± 0.005 | 0.132 ± 0.002 | 2.27× |
| Sort with limit | 5,000 | 1.057 ± 0.021 | 0.158 ± 0.001 | 6.70× |
| Top 3 per team | 5,000 | 1.686 ± 0.011 | 0.115 ± 0.004 | 14.66× |
| Filtered aggregate | 5,000 | 0.854 ± 0.006 | 0.102 ± 0.004 | 8.39× |
| Date bucketing | 5,000 | 0.620 ± 0.004 | 0.064 ± 0.003 | 9.75× |
| JSON extraction | 5,000 | 1.022 ± 0.010 | 0.107 ± 0.004 | 9.54× |
| Bulk append | 5,000 | 0.184 ± 0.004 | 0.042 ± 0.002 | 4.43× |
| Small commits | 5,000 | 0.051 ± 0.002 | 0.031 ± 0.003 | 1.63× |
| Indexed update commit | 5,000 | 0.148 ± 0.004 | 0.048 ± 0.003 | 3.10× |
| Range delete commit | 5,000 | 0.084 ± 0.004 | 0.035 ± 0.004 | 2.39× |
| Update and delete rollback | 5,000 | 0.048 ± 0.002 | 0.031 ± 0.002 | 1.56× |
| Key hits and misses | 20,000 | 0.368 ± 0.004 | 0.307 ± 0.007 | 1.20× |
| Secondary index | 20,000 | 1.044 ± 0.007 | 0.240 ± 0.005 | 4.36× |
| Primary key ranges | 20,000 | 0.250 ± 0.005 | 0.124 ± 0.006 | 2.02× |
| Aggregate | 20,000 | 4.638 ± 0.051 | 0.342 ± 0.006 | 13.54× |
| Numeric filter | 20,000 | 4.954 ± 0.030 | 0.668 ± 0.014 | 7.41× |
| Text filter | 20,000 | 7.465 ± 0.079 | 1.232 ± 0.028 | 6.06× |
| Group by | 20,000 | 14.230 ± 0.126 | 1.188 ± 0.026 | 11.98× |
| Inner join | 20,000 | 0.316 ± 0.007 | 0.148 ± 0.007 | 2.13× |
| Sort with limit | 20,000 | 3.458 ± 0.028 | 0.380 ± 0.006 | 9.10× |
| Top 3 per team | 20,000 | 7.197 ± 0.194 | 0.386 ± 0.029 | 18.66× |
| Filtered aggregate | 20,000 | 4.075 ± 0.124 | 0.375 ± 0.026 | 10.88× |
| Date bucketing | 20,000 | 2.594 ± 0.071 | 0.244 ± 0.021 | 10.63× |
| JSON extraction | 20,000 | 4.149 ± 0.052 | 0.407 ± 0.007 | 10.20× |
| Bulk append | 20,000 | 0.284 ± 0.004 | 0.051 ± 0.003 | 5.61× |
| Small commits | 20,000 | 0.062 ± 0.001 | 0.037 ± 0.004 | 1.70× |
| Indexed update commit | 20,000 | 0.191 ± 0.009 | 0.070 ± 0.002 | 2.72× |
| Range delete commit | 20,000 | 0.112 ± 0.002 | 0.048 ± 0.003 | 2.33× |
| Update and delete rollback | 20,000 | 0.060 ± 0.003 | 0.041 ± 0.004 | 1.48× |
| Key hits and misses | 100,000 | 0.384 ± 0.004 | 0.337 ± 0.006 | 1.14× |
| Secondary index | 100,000 | 5.354 ± 0.052 | 2.589 ± 0.114 | 2.07× |
| Primary key ranges | 100,000 | 0.246 ± 0.003 | 0.152 ± 0.003 | 1.62× |
| Aggregate | 100,000 | 23.538 ± 0.300 | 4.663 ± 0.143 | 5.05× |
| Numeric filter | 100,000 | 25.151 ± 0.407 | 6.739 ± 0.238 | 3.73× |
| Text filter | 100,000 | 37.980 ± 0.292 | 13.300 ± 0.390 | 2.86× |
| Group by | 100,000 | 97.065 ± 0.735 | 14.239 ± 0.544 | 6.82× |
| Inner join | 100,000 | 0.313 ± 0.005 | 0.164 ± 0.005 | 1.91× |
| Sort with limit | 100,000 | 16.395 ± 0.332 | 3.161 ± 0.115 | 5.19× |
| Top 3 per team | 100,000 | 42.673 ± 0.274 | 3.419 ± 0.091 | 12.48× |
| Filtered aggregate | 100,000 | 26.971 ± 0.206 | 4.569 ± 0.161 | 5.90× |
| Date bucketing | 100,000 | 16.821 ± 0.709 | 2.241 ± 0.070 | 7.50× |
| JSON extraction | 100,000 | 20.532 ± 0.237 | 2.606 ± 0.019 | 7.88× |
| Bulk append | 100,000 | 0.639 ± 0.007 | 0.324 ± 0.007 | 1.98× |
| Small commits | 100,000 | 0.062 ± 0.003 | 0.049 ± 0.001 | 1.28× |
| Indexed update commit | 100,000 | 0.222 ± 0.005 | 0.093 ± 0.002 | 2.39× |
| Range delete commit | 100,000 | 0.152 ± 0.006 | 0.125 ± 0.005 | 1.21× |
| Update and delete rollback | 100,000 | 0.067 ± 0.003 | 0.051 ± 0.001 | 1.30× |
