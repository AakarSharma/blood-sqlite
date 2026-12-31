# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 20 measured pairs after 4 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fde8ee6fae88` with a clean working tree.

## CLI wall time

SQLite CLI 3.55.0 (`34fc8403d2db`) and Blood SQLite (`4cf689bc80df`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 3.139 ± 0.366 | 3.052 ± 0.379 | 1.03× |
| Memory bulk insert | 1,000 | 2.966 ± 0.054 | 2.574 ± 0.121 | 1.15× |
| File bulk create | 1,000 | 3.524 ± 0.089 | 3.012 ± 0.046 | 1.17× |
| File bulk append | 1,000 | 2.922 ± 0.115 | 2.683 ± 0.028 | 1.09× |
| File small commits | 1,000 | 3.744 ± 0.163 | 3.366 ± 0.190 | 1.11× |
| File indexed update commit | 1,000 | 3.015 ± 0.155 | 2.879 ± 0.190 | 1.05× |
| File range delete commit | 1,000 | 2.881 ± 0.120 | 2.755 ± 0.128 | 1.05× |
| File update and delete rollback | 1,000 | 2.764 ± 0.060 | 2.390 ± 0.071 | 1.16× |
| File key hits and misses | 1,000 | 4.596 ± 0.146 | 2.911 ± 0.143 | 1.58× |
| File secondary index | 1,000 | 3.323 ± 0.119 | 3.025 ± 0.201 | 1.10× |
| File primary key ranges | 1,000 | 3.503 ± 0.512 | 2.865 ± 0.452 | 1.22× |
| File aggregate | 1,000 | 4.110 ± 0.334 | 3.600 ± 0.208 | 1.14× |
| File numeric filter | 1,000 | 3.440 ± 0.177 | 3.077 ± 0.129 | 1.12× |
| File text filter | 1,000 | 3.273 ± 0.120 | 2.855 ± 0.168 | 1.15× |
| File group by | 1,000 | 3.800 ± 0.158 | 3.052 ± 0.185 | 1.25× |
| File inner join | 1,000 | 4.017 ± 0.182 | 3.268 ± 0.098 | 1.23× |
| File sort with limit | 1,000 | 3.593 ± 0.241 | 3.019 ± 0.272 | 1.19× |
| File top 3 per team | 1,000 | 3.203 ± 0.084 | 2.868 ± 0.177 | 1.12× |
| File filtered aggregate | 1,000 | 2.747 ± 0.042 | 2.482 ± 0.051 | 1.11× |
| File date bucketing | 1,000 | 2.691 ± 0.057 | 2.489 ± 0.073 | 1.08× |
| File json extraction | 1,000 | 2.757 ± 0.057 | 2.474 ± 0.038 | 1.11× |
| File reopen and key hit | 1,000 | 2.479 ± 0.093 | 2.357 ± 0.081 | 1.05× |
| Memory bulk insert | 5,000 | 4.878 ± 0.128 | 3.668 ± 0.065 | 1.33× |
| File bulk create | 5,000 | 5.260 ± 0.146 | 4.054 ± 0.137 | 1.30× |
| File bulk append | 5,000 | 3.569 ± 0.197 | 3.190 ± 0.195 | 1.12× |
| File small commits | 5,000 | 3.743 ± 0.133 | 3.493 ± 0.087 | 1.07× |
| File indexed update commit | 5,000 | 3.478 ± 0.355 | 3.416 ± 0.310 | 1.02× |
| File range delete commit | 5,000 | 3.070 ± 0.086 | 2.933 ± 0.065 | 1.05× |
| File update and delete rollback | 5,000 | 2.893 ± 0.124 | 2.520 ± 0.084 | 1.15× |
| File key hits and misses | 5,000 | 4.330 ± 0.094 | 2.792 ± 0.050 | 1.55× |
| File secondary index | 5,000 | 2.942 ± 0.046 | 2.504 ± 0.051 | 1.18× |
| File primary key ranges | 5,000 | 2.999 ± 0.054 | 2.423 ± 0.039 | 1.24× |
| File aggregate | 5,000 | 3.881 ± 0.205 | 2.680 ± 0.113 | 1.45× |
| File numeric filter | 5,000 | 4.022 ± 0.185 | 2.854 ± 0.174 | 1.41× |
| File text filter | 5,000 | 4.439 ± 0.051 | 2.940 ± 0.057 | 1.51× |
| File group by | 5,000 | 5.676 ± 0.104 | 2.913 ± 0.110 | 1.95× |
| File inner join | 5,000 | 3.150 ± 0.064 | 2.570 ± 0.065 | 1.23× |
| File sort with limit | 5,000 | 3.680 ± 0.067 | 2.663 ± 0.065 | 1.38× |
| File top 3 per team | 5,000 | 4.259 ± 0.073 | 2.673 ± 0.157 | 1.59× |
| File filtered aggregate | 5,000 | 3.423 ± 0.083 | 2.683 ± 0.069 | 1.28× |
| File date bucketing | 5,000 | 3.162 ± 0.052 | 2.594 ± 0.102 | 1.22× |
| File json extraction | 5,000 | 3.511 ± 0.050 | 2.620 ± 0.060 | 1.34× |
| File reopen and key hit | 5,000 | 2.512 ± 0.080 | 2.295 ± 0.052 | 1.09× |
| Memory bulk insert | 20,000 | 12.317 ± 0.092 | 7.763 ± 0.136 | 1.59× |
| File bulk create | 20,000 | 13.169 ± 0.392 | 8.465 ± 0.205 | 1.56× |
| File bulk append | 20,000 | 4.232 ± 0.211 | 3.478 ± 0.109 | 1.22× |
| File small commits | 20,000 | 4.371 ± 0.282 | 4.226 ± 0.333 | 1.03× |
| File indexed update commit | 20,000 | 4.053 ± 0.203 | 3.778 ± 0.318 | 1.07× |
| File range delete commit | 20,000 | 3.761 ± 0.241 | 3.652 ± 0.101 | 1.03× |
| File update and delete rollback | 20,000 | 3.587 ± 0.151 | 2.908 ± 0.146 | 1.23× |
| File key hits and misses | 20,000 | 4.561 ± 0.091 | 3.045 ± 0.057 | 1.50× |
| File secondary index | 20,000 | 4.519 ± 0.140 | 3.313 ± 0.129 | 1.36× |
| File primary key ranges | 20,000 | 3.268 ± 0.115 | 2.723 ± 0.079 | 1.20× |
| File aggregate | 20,000 | 7.365 ± 0.068 | 3.128 ± 0.068 | 2.35× |
| File numeric filter | 20,000 | 7.831 ± 0.072 | 3.737 ± 0.059 | 2.10× |
| File text filter | 20,000 | 10.199 ± 0.251 | 4.468 ± 0.204 | 2.28× |
| File group by | 20,000 | 16.596 ± 0.133 | 4.058 ± 0.086 | 4.09× |
| File inner join | 20,000 | 3.714 ± 0.524 | 3.025 ± 0.378 | 1.23× |
| File sort with limit | 20,000 | 6.190 ± 0.048 | 3.339 ± 0.083 | 1.85× |
| File top 3 per team | 20,000 | 9.672 ± 0.086 | 3.210 ± 0.094 | 3.01× |
| File filtered aggregate | 20,000 | 6.553 ± 0.065 | 3.289 ± 0.049 | 1.99× |
| File date bucketing | 20,000 | 5.308 ± 0.066 | 3.176 ± 0.110 | 1.67× |
| File json extraction | 20,000 | 6.684 ± 0.065 | 3.474 ± 0.094 | 1.92× |
| File reopen and key hit | 20,000 | 2.731 ± 0.054 | 2.550 ± 0.052 | 1.07× |
| Memory bulk insert | 100,000 | 57.842 ± 0.667 | 30.102 ± 0.290 | 1.92× |
| File bulk create | 100,000 | 60.676 ± 1.336 | 32.450 ± 0.265 | 1.87× |
| File bulk append | 100,000 | 7.780 ± 0.490 | 6.012 ± 0.204 | 1.29× |
| File small commits | 100,000 | 5.020 ± 0.185 | 5.644 ± 0.140 | 0.89× |
| File indexed update commit | 100,000 | 5.373 ± 0.246 | 5.888 ± 0.196 | 0.91× |
| File range delete commit | 100,000 | 5.181 ± 0.165 | 5.752 ± 0.221 | 0.90× |
| File update and delete rollback | 100,000 | 3.937 ± 0.077 | 3.368 ± 0.067 | 1.17× |
| File key hits and misses | 100,000 | 5.344 ± 0.331 | 3.491 ± 0.171 | 1.53× |
| File secondary index | 100,000 | 18.437 ± 0.446 | 6.042 ± 0.225 | 3.05× |
| File primary key ranges | 100,000 | 3.555 ± 0.129 | 3.183 ± 0.171 | 1.12× |
| File aggregate | 100,000 | 29.173 ± 0.345 | 6.031 ± 0.063 | 4.84× |
| File numeric filter | 100,000 | 31.978 ± 0.433 | 8.961 ± 0.123 | 3.57× |
| File text filter | 100,000 | 44.008 ± 0.398 | 12.428 ± 0.277 | 3.54× |
| File group by | 100,000 | 103.869 ± 1.215 | 10.612 ± 0.147 | 9.79× |
| File inner join | 100,000 | 3.504 ± 0.067 | 2.898 ± 0.075 | 1.21× |
| File sort with limit | 100,000 | 21.941 ± 0.401 | 6.662 ± 0.140 | 3.29× |
| File top 3 per team | 100,000 | 46.871 ± 0.637 | 6.545 ± 0.121 | 7.16× |
| File filtered aggregate | 100,000 | 31.780 ± 0.953 | 7.045 ± 0.188 | 4.51× |
| File date bucketing | 100,000 | 19.854 ± 0.296 | 5.979 ± 0.126 | 3.32× |
| File json extraction | 100,000 | 23.831 ± 0.233 | 7.963 ± 0.064 | 2.99× |
| File reopen and key hit | 100,000 | 2.752 ± 0.064 | 2.551 ± 0.050 | 1.08× |

## Steady-state SQL time

SQLite library 3.55.0 (`a5b51c3813d5`) and Blood SQLite (`4cf689bc80df`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.323 ± 0.003 | 0.282 ± 0.003 | 1.15× |
| Secondary index | 1,000 | 0.080 ± 0.001 | 0.052 ± 0.002 | 1.53× |
| Primary key ranges | 1,000 | 0.219 ± 0.002 | 0.117 ± 0.002 | 1.87× |
| Aggregate | 1,000 | 0.231 ± 0.004 | 0.040 ± 0.002 | 5.78× |
| Numeric filter | 1,000 | 0.247 ± 0.002 | 0.065 ± 0.003 | 3.80× |
| Text filter | 1,000 | 0.370 ± 0.002 | 0.090 ± 0.003 | 4.13× |
| Group by | 1,000 | 0.582 ± 0.011 | 0.123 ± 0.003 | 4.75× |
| Inner join | 1,000 | 0.283 ± 0.003 | 0.138 ± 0.003 | 2.06× |
| Sort with limit | 1,000 | 0.333 ± 0.004 | 0.092 ± 0.002 | 3.60× |
| Top 3 per team | 1,000 | 0.350 ± 0.011 | 0.070 ± 0.005 | 5.00× |
| Filtered aggregate | 1,000 | 0.176 ± 0.004 | 0.055 ± 0.002 | 3.22× |
| Date bucketing | 1,000 | 0.133 ± 0.003 | 0.037 ± 0.002 | 3.56× |
| JSON extraction | 1,000 | 0.205 ± 0.004 | 0.038 ± 0.004 | 5.34× |
| Bulk append | 1,000 | 0.141 ± 0.002 | 0.052 ± 0.003 | 2.73× |
| Small commits | 1,000 | 0.037 ± 0.002 | 0.031 ± 0.002 | 1.22× |
| Indexed update commit | 1,000 | 0.072 ± 0.001 | 0.037 ± 0.004 | 1.93× |
| Range delete commit | 1,000 | 0.042 ± 0.001 | 0.024 ± 0.003 | 1.73× |
| Update and delete rollback | 1,000 | 0.042 ± 0.002 | 0.031 ± 0.003 | 1.36× |
| Key hits and misses | 5,000 | 0.357 ± 0.006 | 0.286 ± 0.007 | 1.25× |
| Secondary index | 5,000 | 0.269 ± 0.006 | 0.083 ± 0.002 | 3.24× |
| Primary key ranges | 5,000 | 0.229 ± 0.005 | 0.112 ± 0.002 | 2.04× |
| Aggregate | 5,000 | 1.160 ± 0.013 | 0.094 ± 0.004 | 12.37× |
| Numeric filter | 5,000 | 1.236 ± 0.006 | 0.179 ± 0.002 | 6.92× |
| Text filter | 5,000 | 1.839 ± 0.013 | 0.303 ± 0.005 | 6.07× |
| Group by | 5,000 | 2.977 ± 0.041 | 0.325 ± 0.004 | 9.16× |
| Inner join | 5,000 | 0.302 ± 0.012 | 0.133 ± 0.003 | 2.27× |
| Sort with limit | 5,000 | 1.045 ± 0.013 | 0.160 ± 0.003 | 6.51× |
| Top 3 per team | 5,000 | 1.688 ± 0.019 | 0.119 ± 0.005 | 14.15× |
| Filtered aggregate | 5,000 | 0.845 ± 0.005 | 0.104 ± 0.003 | 8.11× |
| Date bucketing | 5,000 | 0.609 ± 0.009 | 0.067 ± 0.004 | 9.08× |
| JSON extraction | 5,000 | 1.013 ± 0.009 | 0.112 ± 0.002 | 9.01× |
| Bulk append | 5,000 | 0.186 ± 0.009 | 0.052 ± 0.004 | 3.59× |
| Small commits | 5,000 | 0.051 ± 0.002 | 0.038 ± 0.002 | 1.35× |
| Indexed update commit | 5,000 | 0.146 ± 0.006 | 0.057 ± 0.003 | 2.56× |
| Range delete commit | 5,000 | 0.081 ± 0.004 | 0.035 ± 0.003 | 2.33× |
| Update and delete rollback | 5,000 | 0.046 ± 0.002 | 0.034 ± 0.004 | 1.35× |
| Key hits and misses | 20,000 | 0.366 ± 0.004 | 0.295 ± 0.005 | 1.24× |
| Secondary index | 20,000 | 1.034 ± 0.006 | 0.248 ± 0.010 | 4.18× |
| Primary key ranges | 20,000 | 0.244 ± 0.007 | 0.121 ± 0.004 | 2.02× |
| Aggregate | 20,000 | 4.596 ± 0.051 | 0.330 ± 0.010 | 13.92× |
| Numeric filter | 20,000 | 4.894 ± 0.018 | 0.649 ± 0.004 | 7.54× |
| Text filter | 20,000 | 7.358 ± 0.037 | 1.191 ± 0.009 | 6.18× |
| Group by | 20,000 | 13.980 ± 0.155 | 1.180 ± 0.026 | 11.85× |
| Inner join | 20,000 | 0.313 ± 0.007 | 0.141 ± 0.003 | 2.22× |
| Sort with limit | 20,000 | 3.455 ± 0.056 | 0.377 ± 0.007 | 9.17× |
| Top 3 per team | 20,000 | 6.930 ± 0.036 | 0.368 ± 0.007 | 18.83× |
| Filtered aggregate | 20,000 | 3.886 ± 0.029 | 0.344 ± 0.010 | 11.31× |
| Date bucketing | 20,000 | 2.498 ± 0.021 | 0.221 ± 0.007 | 11.29× |
| JSON extraction | 20,000 | 4.074 ± 0.026 | 0.405 ± 0.004 | 10.05× |
| Bulk append | 20,000 | 0.281 ± 0.007 | 0.050 ± 0.002 | 5.64× |
| Small commits | 20,000 | 0.062 ± 0.002 | 0.038 ± 0.004 | 1.63× |
| Indexed update commit | 20,000 | 0.167 ± 0.005 | 0.062 ± 0.002 | 2.69× |
| Range delete commit | 20,000 | 0.108 ± 0.004 | 0.047 ± 0.004 | 2.32× |
| Update and delete rollback | 20,000 | 0.059 ± 0.003 | 0.040 ± 0.004 | 1.47× |
| Key hits and misses | 100,000 | 0.382 ± 0.005 | 0.338 ± 0.007 | 1.13× |
| Secondary index | 100,000 | 5.326 ± 0.038 | 2.732 ± 0.086 | 1.95× |
| Primary key ranges | 100,000 | 0.250 ± 0.004 | 0.153 ± 0.004 | 1.63× |
| Aggregate | 100,000 | 23.710 ± 0.343 | 5.114 ± 0.304 | 4.64× |
| Numeric filter | 100,000 | 24.945 ± 0.205 | 7.185 ± 0.314 | 3.47× |
| Text filter | 100,000 | 37.550 ± 0.325 | 13.005 ± 0.690 | 2.89× |
| Group by | 100,000 | 97.748 ± 1.450 | 14.078 ± 0.703 | 6.94× |
| Inner join | 100,000 | 0.311 ± 0.005 | 0.159 ± 0.006 | 1.96× |
| Sort with limit | 100,000 | 16.715 ± 0.387 | 3.179 ± 0.082 | 5.26× |
| Top 3 per team | 100,000 | 42.645 ± 0.506 | 3.499 ± 0.087 | 12.19× |
| Filtered aggregate | 100,000 | 27.064 ± 0.493 | 4.346 ± 0.127 | 6.23× |
| Date bucketing | 100,000 | 16.043 ± 0.267 | 2.172 ± 0.044 | 7.39× |
| JSON extraction | 100,000 | 20.571 ± 0.178 | 2.658 ± 0.054 | 7.74× |
| Bulk append | 100,000 | 0.650 ± 0.017 | 0.364 ± 0.013 | 1.79× |
| Small commits | 100,000 | 0.061 ± 0.003 | 0.050 ± 0.004 | 1.21× |
| Indexed update commit | 100,000 | 0.218 ± 0.004 | 0.096 ± 0.003 | 2.27× |
| Range delete commit | 100,000 | 0.148 ± 0.005 | 0.130 ± 0.009 | 1.14× |
| Update and delete rollback | 100,000 | 0.066 ± 0.003 | 0.053 ± 0.004 | 1.24× |
