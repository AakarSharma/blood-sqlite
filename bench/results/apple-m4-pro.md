# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fe9dd531e307` with a clean working tree.

## CLI wall time

SQLite CLI 3.51.0 (`96f2e9df7e30`) and Blood SQLite (`f4669a401c9a`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.597 ± 0.064 | 2.092 ± 0.065 | 1.24× |
| Memory bulk insert | 1,000 | 3.447 ± 0.038 | 2.443 ± 0.045 | 1.41× |
| File bulk create | 1,000 | 3.964 ± 0.224 | 10.925 ± 0.865 | 0.36× |
| File bulk append | 1,000 | 3.600 ± 0.256 | 11.116 ± 0.663 | 0.32× |
| File small commits | 1,000 | 4.534 ± 0.263 | 33.190 ± 1.742 | 0.14× |
| File indexed update commit | 1,000 | 3.428 ± 0.160 | 10.119 ± 0.402 | 0.34× |
| File range delete commit | 1,000 | 3.138 ± 0.152 | 10.057 ± 0.427 | 0.31× |
| File update and delete rollback | 1,000 | 2.951 ± 0.039 | 2.390 ± 0.044 | 1.23× |
| File key hits and misses | 1,000 | 4.959 ± 0.139 | 2.736 ± 0.054 | 1.81× |
| File secondary index | 1,000 | 3.351 ± 0.159 | 2.458 ± 0.047 | 1.36× |
| File primary key ranges | 1,000 | 3.770 ± 0.263 | 2.526 ± 0.025 | 1.49× |
| File aggregate | 1,000 | 3.434 ± 0.265 | 2.379 ± 0.048 | 1.44× |
| File numeric filter | 1,000 | 3.366 ± 0.254 | 2.460 ± 0.044 | 1.37× |
| File text filter | 1,000 | 3.488 ± 0.186 | 2.477 ± 0.026 | 1.41× |
| File group by | 1,000 | 3.636 ± 0.184 | 2.477 ± 0.026 | 1.47× |
| File inner join | 1,000 | 3.648 ± 0.131 | 2.396 ± 0.056 | 1.52× |
| File sort with limit | 1,000 | 3.290 ± 0.124 | 2.415 ± 0.050 | 1.36× |
| File top 3 per team | 1,000 | 3.260 ± 0.187 | 2.365 ± 0.043 | 1.38× |
| File filtered aggregate | 1,000 | 3.087 ± 0.137 | 2.373 ± 0.027 | 1.30× |
| File date bucketing | 1,000 | 2.966 ± 0.149 | 2.320 ± 0.036 | 1.28× |
| File json extraction | 1,000 | 3.314 ± 0.279 | 2.450 ± 0.040 | 1.35× |
| File reopen and key hit | 1,000 | 3.183 ± 0.405 | 2.335 ± 0.065 | 1.36× |
| Memory bulk insert | 5,000 | 5.652 ± 0.139 | 3.686 ± 0.089 | 1.53× |
| File bulk create | 5,000 | 5.956 ± 0.116 | 11.669 ± 0.643 | 0.51× |
| File bulk append | 5,000 | 3.408 ± 0.068 | 10.464 ± 0.200 | 0.33× |
| File small commits | 5,000 | 4.818 ± 0.337 | 33.509 ± 1.920 | 0.14× |
| File indexed update commit | 5,000 | 3.583 ± 0.231 | 9.858 ± 0.384 | 0.36× |
| File range delete commit | 5,000 | 3.265 ± 0.061 | 9.844 ± 0.181 | 0.33× |
| File update and delete rollback | 5,000 | 3.138 ± 0.113 | 2.618 ± 0.123 | 1.20× |
| File key hits and misses | 5,000 | 5.044 ± 0.238 | 2.733 ± 0.050 | 1.85× |
| File secondary index | 5,000 | 3.456 ± 0.137 | 2.493 ± 0.050 | 1.39× |
| File primary key ranges | 5,000 | 3.434 ± 0.136 | 2.384 ± 0.064 | 1.44× |
| File aggregate | 5,000 | 4.366 ± 0.157 | 2.522 ± 0.056 | 1.73× |
| File numeric filter | 5,000 | 4.268 ± 0.193 | 2.701 ± 0.090 | 1.58× |
| File text filter | 5,000 | 5.054 ± 0.194 | 2.824 ± 0.032 | 1.79× |
| File group by | 5,000 | 7.205 ± 0.272 | 3.205 ± 0.305 | 2.25× |
| File inner join | 5,000 | 3.610 ± 0.178 | 2.474 ± 0.080 | 1.46× |
| File sort with limit | 5,000 | 4.267 ± 0.234 | 2.682 ± 0.086 | 1.59× |
| File top 3 per team | 5,000 | 4.741 ± 0.163 | 2.543 ± 0.059 | 1.86× |
| File filtered aggregate | 5,000 | 3.854 ± 0.105 | 2.511 ± 0.069 | 1.53× |
| File date bucketing | 5,000 | 3.513 ± 0.069 | 2.410 ± 0.037 | 1.46× |
| File json extraction | 5,000 | 4.008 ± 0.100 | 2.572 ± 0.043 | 1.56× |
| File reopen and key hit | 5,000 | 2.809 ± 0.171 | 2.274 ± 0.055 | 1.24× |
| Memory bulk insert | 20,000 | 15.120 ± 0.406 | 8.081 ± 0.151 | 1.87× |
| File bulk create | 20,000 | 15.343 ± 0.298 | 16.977 ± 0.545 | 0.90× |
| File bulk append | 20,000 | 5.813 ± 0.426 | 11.614 ± 0.321 | 0.50× |
| File small commits | 20,000 | 5.184 ± 0.349 | 33.960 ± 0.755 | 0.15× |
| File indexed update commit | 20,000 | 3.791 ± 0.173 | 10.835 ± 0.396 | 0.35× |
| File range delete commit | 20,000 | 3.874 ± 0.202 | 11.367 ± 0.406 | 0.34× |
| File update and delete rollback | 20,000 | 3.496 ± 0.183 | 3.086 ± 0.046 | 1.13× |
| File key hits and misses | 20,000 | 5.265 ± 0.157 | 2.921 ± 0.090 | 1.80× |
| File secondary index | 20,000 | 4.756 ± 0.142 | 2.994 ± 0.074 | 1.59× |
| File primary key ranges | 20,000 | 3.558 ± 0.133 | 2.525 ± 0.041 | 1.41× |
| File aggregate | 20,000 | 9.071 ± 0.116 | 3.008 ± 0.036 | 3.02× |
| File numeric filter | 20,000 | 8.810 ± 0.230 | 3.779 ± 0.075 | 2.33× |
| File text filter | 20,000 | 12.037 ± 0.203 | 4.270 ± 0.086 | 2.82× |
| File group by | 20,000 | 18.835 ± 0.145 | 3.752 ± 0.075 | 5.02× |
| File inner join | 20,000 | 3.561 ± 0.145 | 2.535 ± 0.064 | 1.40× |
| File sort with limit | 20,000 | 7.181 ± 0.196 | 3.417 ± 0.078 | 2.10× |
| File top 3 per team | 20,000 | 11.949 ± 0.372 | 3.326 ± 0.072 | 3.59× |
| File filtered aggregate | 20,000 | 7.667 ± 0.227 | 3.198 ± 0.115 | 2.40× |
| File date bucketing | 20,000 | 5.880 ± 0.146 | 2.970 ± 0.060 | 1.98× |
| File json extraction | 20,000 | 7.856 ± 0.140 | 3.487 ± 0.022 | 2.25× |
| File reopen and key hit | 20,000 | 2.868 ± 0.144 | 2.354 ± 0.046 | 1.22× |
| Memory bulk insert | 100,000 | 66.669 ± 0.485 | 32.072 ± 0.106 | 2.08× |
| File bulk create | 100,000 | 67.574 ± 0.807 | 43.502 ± 0.748 | 1.55× |
| File bulk append | 100,000 | 12.613 ± 3.385 | 16.026 ± 0.808 | 0.79× |
| File small commits | 100,000 | 5.724 ± 0.031 | 40.982 ± 0.860 | 0.14× |
| File indexed update commit | 100,000 | 5.713 ± 0.153 | 15.321 ± 0.616 | 0.37× |
| File range delete commit | 100,000 | 5.613 ± 0.119 | 15.499 ± 0.520 | 0.36× |
| File update and delete rollback | 100,000 | 4.589 ± 0.122 | 5.598 ± 0.059 | 0.82× |
| File key hits and misses | 100,000 | 5.979 ± 0.106 | 3.149 ± 0.055 | 1.90× |
| File secondary index | 100,000 | 13.009 ± 0.290 | 5.367 ± 0.080 | 2.42× |
| File primary key ranges | 100,000 | 3.927 ± 0.200 | 2.765 ± 0.069 | 1.42× |
| File aggregate | 100,000 | 34.268 ± 0.691 | 6.005 ± 0.219 | 5.71× |
| File numeric filter | 100,000 | 32.767 ± 0.252 | 9.416 ± 0.105 | 3.48× |
| File text filter | 100,000 | 47.918 ± 0.390 | 11.989 ± 0.059 | 4.00× |
| File group by | 100,000 | 93.541 ± 0.552 | 9.013 ± 0.251 | 10.38× |
| File inner join | 100,000 | 3.959 ± 0.262 | 2.776 ± 0.076 | 1.43× |
| File sort with limit | 100,000 | 23.668 ± 0.202 | 7.657 ± 0.086 | 3.09× |
| File top 3 per team | 100,000 | 51.625 ± 0.622 | 6.771 ± 0.207 | 7.62× |
| File filtered aggregate | 100,000 | 30.127 ± 0.305 | 6.533 ± 0.189 | 4.61× |
| File date bucketing | 100,000 | 19.612 ± 0.163 | 5.887 ± 0.199 | 3.33× |
| File json extraction | 100,000 | 29.309 ± 0.430 | 8.250 ± 0.138 | 3.55× |
| File reopen and key hit | 100,000 | 3.261 ± 0.276 | 2.548 ± 0.079 | 1.28× |

## Steady-state SQL time

SQLite library 3.51.0 (`effafafbeea4`) and Blood SQLite (`f4669a401c9a`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.412 ± 0.003 | 0.261 ± 0.002 | 1.58× |
| Secondary index | 1,000 | 0.081 ± 0.003 | 0.049 ± 0.001 | 1.65× |
| Primary key ranges | 1,000 | 0.175 ± 0.002 | 0.115 ± 0.002 | 1.52× |
| Aggregate | 1,000 | 0.246 ± 0.001 | 0.038 ± 0.001 | 6.49× |
| Numeric filter | 1,000 | 0.265 ± 0.003 | 0.060 ± 0.002 | 4.38× |
| Text filter | 1,000 | 0.382 ± 0.001 | 0.086 ± 0.002 | 4.46× |
| Group by | 1,000 | 0.613 ± 0.021 | 0.116 ± 0.002 | 5.28× |
| Inner join | 1,000 | 0.242 ± 0.004 | 0.135 ± 0.001 | 1.79× |
| Sort with limit | 1,000 | 0.349 ± 0.002 | 0.092 ± 0.002 | 3.78× |
| Top 3 per team | 1,000 | 0.368 ± 0.002 | 0.060 ± 0.001 | 6.13× |
| Filtered aggregate | 1,000 | 0.187 ± 0.002 | 0.047 ± 0.001 | 3.98× |
| Date bucketing | 1,000 | 0.132 ± 0.001 | 0.028 ± 0.002 | 4.76× |
| JSON extraction | 1,000 | 0.214 ± 0.002 | 0.036 ± 0.003 | 6.02× |
| Bulk append | 1,000 | 0.134 ± 0.003 | 0.053 ± 0.002 | 2.52× |
| Small commits | 1,000 | 0.035 ± 0.002 | 0.032 ± 0.003 | 1.12× |
| Indexed update commit | 1,000 | 0.070 ± 0.002 | 0.034 ± 0.002 | 2.06× |
| Range delete commit | 1,000 | 0.037 ± 0.001 | 0.022 ± 0.001 | 1.71× |
| Update and delete rollback | 1,000 | 0.031 ± 0.002 | 0.028 ± 0.001 | 1.09× |
| Key hits and misses | 5,000 | 0.439 ± 0.011 | 0.259 ± 0.002 | 1.69× |
| Secondary index | 5,000 | 0.247 ± 0.011 | 0.084 ± 0.002 | 2.96× |
| Primary key ranges | 5,000 | 0.196 ± 0.004 | 0.112 ± 0.002 | 1.75× |
| Aggregate | 5,000 | 1.302 ± 0.032 | 0.092 ± 0.001 | 14.19× |
| Numeric filter | 5,000 | 1.329 ± 0.024 | 0.174 ± 0.004 | 7.65× |
| Text filter | 5,000 | 1.907 ± 0.023 | 0.296 ± 0.003 | 6.45× |
| Group by | 5,000 | 3.159 ± 0.035 | 0.326 ± 0.020 | 9.70× |
| Inner join | 5,000 | 0.256 ± 0.008 | 0.133 ± 0.002 | 1.93× |
| Sort with limit | 5,000 | 1.146 ± 0.009 | 0.161 ± 0.002 | 7.14× |
| Top 3 per team | 5,000 | 1.855 ± 0.010 | 0.120 ± 0.003 | 15.42× |
| Filtered aggregate | 5,000 | 0.924 ± 0.009 | 0.103 ± 0.005 | 9.02× |
| Date bucketing | 5,000 | 0.640 ± 0.011 | 0.061 ± 0.002 | 10.49× |
| JSON extraction | 5,000 | 1.067 ± 0.021 | 0.106 ± 0.002 | 10.06× |
| Bulk append | 5,000 | 0.169 ± 0.004 | 0.046 ± 0.004 | 3.66× |
| Small commits | 5,000 | 0.048 ± 0.001 | 0.038 ± 0.003 | 1.26× |
| Indexed update commit | 5,000 | 0.142 ± 0.005 | 0.059 ± 0.003 | 2.40× |
| Range delete commit | 5,000 | 0.075 ± 0.003 | 0.035 ± 0.003 | 2.15× |
| Update and delete rollback | 5,000 | 0.038 ± 0.003 | 0.030 ± 0.003 | 1.28× |
| Key hits and misses | 20,000 | 0.471 ± 0.005 | 0.280 ± 0.003 | 1.69× |
| Secondary index | 20,000 | 0.988 ± 0.005 | 0.250 ± 0.007 | 3.95× |
| Primary key ranges | 20,000 | 0.202 ± 0.003 | 0.116 ± 0.002 | 1.74× |
| Aggregate | 20,000 | 5.048 ± 0.048 | 0.337 ± 0.006 | 15.00× |
| Numeric filter | 20,000 | 5.373 ± 0.126 | 0.667 ± 0.008 | 8.06× |
| Text filter | 20,000 | 7.742 ± 0.053 | 1.193 ± 0.014 | 6.49× |
| Group by | 20,000 | 14.713 ± 0.052 | 1.143 ± 0.021 | 12.87× |
| Inner join | 20,000 | 0.268 ± 0.005 | 0.141 ± 0.007 | 1.90× |
| Sort with limit | 20,000 | 3.812 ± 0.022 | 0.386 ± 0.003 | 9.87× |
| Top 3 per team | 20,000 | 7.726 ± 0.036 | 0.391 ± 0.009 | 19.75× |
| Filtered aggregate | 20,000 | 4.276 ± 0.030 | 0.352 ± 0.015 | 12.16× |
| Date bucketing | 20,000 | 2.647 ± 0.019 | 0.218 ± 0.009 | 12.12× |
| JSON extraction | 20,000 | 4.319 ± 0.025 | 0.402 ± 0.002 | 10.73× |
| Bulk append | 20,000 | 0.266 ± 0.007 | 0.052 ± 0.000 | 5.16× |
| Small commits | 20,000 | 0.057 ± 0.001 | 0.033 ± 0.004 | 1.70× |
| Indexed update commit | 20,000 | 0.166 ± 0.009 | 0.065 ± 0.004 | 2.57× |
| Range delete commit | 20,000 | 0.092 ± 0.007 | 0.047 ± 0.001 | 1.96× |
| Update and delete rollback | 20,000 | 0.048 ± 0.004 | 0.034 ± 0.004 | 1.40× |
| Key hits and misses | 100,000 | 0.489 ± 0.004 | 0.317 ± 0.007 | 1.54× |
| Secondary index | 100,000 | 5.214 ± 0.020 | 2.207 ± 0.064 | 2.36× |
| Primary key ranges | 100,000 | 0.212 ± 0.006 | 0.151 ± 0.012 | 1.41× |
| Aggregate | 100,000 | 25.863 ± 0.363 | 4.269 ± 0.115 | 6.06× |
| Numeric filter | 100,000 | 26.831 ± 0.344 | 5.729 ± 0.034 | 4.68× |
| Text filter | 100,000 | 38.995 ± 0.180 | 10.980 ± 0.130 | 3.55× |
| Group by | 100,000 | 85.796 ± 0.486 | 10.252 ± 0.172 | 8.37× |
| Inner join | 100,000 | 0.272 ± 0.004 | 0.153 ± 0.003 | 1.78× |
| Sort with limit | 100,000 | 18.145 ± 0.312 | 3.320 ± 0.222 | 5.47× |
| Top 3 per team | 100,000 | 42.642 ± 0.202 | 3.007 ± 0.101 | 14.18× |
| Filtered aggregate | 100,000 | 24.355 ± 0.345 | 4.275 ± 0.891 | 5.70× |
| Date bucketing | 100,000 | 13.801 ± 0.104 | 1.958 ± 0.077 | 7.05× |
| JSON extraction | 100,000 | 21.865 ± 0.109 | 2.498 ± 0.080 | 8.75× |
| Bulk append | 100,000 | 0.643 ± 0.004 | 0.393 ± 0.013 | 1.64× |
| Small commits | 100,000 | 0.062 ± 0.003 | 0.050 ± 0.001 | 1.25× |
| Indexed update commit | 100,000 | 0.214 ± 0.005 | 0.108 ± 0.004 | 1.99× |
| Range delete commit | 100,000 | 0.142 ± 0.006 | 0.118 ± 0.005 | 1.20× |
| Update and delete rollback | 100,000 | 0.064 ± 0.002 | 0.052 ± 0.004 | 1.22× |
