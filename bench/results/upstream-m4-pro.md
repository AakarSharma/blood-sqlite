# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `49330a482b7b` with a clean working tree.

## CLI wall time

SQLite CLI 3.55.0 (`34fc8403d2db`) and Blood SQLite (`1abd4f855ec2`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.323 ± 0.073 | 2.151 ± 0.039 | 1.08× |
| Memory bulk insert | 1,000 | 2.899 ± 0.048 | 2.467 ± 0.045 | 1.17× |
| File bulk create | 1,000 | 3.456 ± 0.067 | 10.538 ± 0.569 | 0.33× |
| File bulk append | 1,000 | 3.088 ± 0.067 | 9.860 ± 0.286 | 0.31× |
| File small commits | 1,000 | 4.493 ± 0.152 | 34.064 ± 1.141 | 0.13× |
| File indexed update commit | 1,000 | 3.128 ± 0.077 | 10.540 ± 0.257 | 0.30× |
| File range delete commit | 1,000 | 3.000 ± 0.085 | 10.431 ± 0.253 | 0.29× |
| File update and delete rollback | 1,000 | 2.834 ± 0.062 | 2.371 ± 0.039 | 1.20× |
| File key hits and misses | 1,000 | 4.320 ± 0.055 | 2.841 ± 0.017 | 1.52× |
| File secondary index | 1,000 | 2.748 ± 0.036 | 2.410 ± 0.046 | 1.14× |
| File primary key ranges | 1,000 | 3.052 ± 0.031 | 2.433 ± 0.026 | 1.25× |
| File aggregate | 1,000 | 2.777 ± 0.038 | 2.470 ± 0.023 | 1.12× |
| File numeric filter | 1,000 | 2.854 ± 0.050 | 2.458 ± 0.053 | 1.16× |
| File text filter | 1,000 | 2.964 ± 0.042 | 2.491 ± 0.053 | 1.19× |
| File group by | 1,000 | 3.211 ± 0.068 | 2.558 ± 0.066 | 1.26× |
| File inner join | 1,000 | 3.272 ± 0.086 | 2.533 ± 0.110 | 1.29× |
| File sort with limit | 1,000 | 2.981 ± 0.050 | 2.482 ± 0.075 | 1.20× |
| File top 3 per team | 1,000 | 2.928 ± 0.046 | 2.437 ± 0.053 | 1.20× |
| File filtered aggregate | 1,000 | 2.721 ± 0.032 | 2.431 ± 0.066 | 1.12× |
| File date bucketing | 1,000 | 2.727 ± 0.039 | 2.430 ± 0.054 | 1.12× |
| File json extraction | 1,000 | 3.188 ± 0.294 | 2.748 ± 0.282 | 1.16× |
| File reopen and key hit | 1,000 | 2.539 ± 0.068 | 2.336 ± 0.055 | 1.09× |
| Memory bulk insert | 5,000 | 4.780 ± 0.087 | 3.628 ± 0.052 | 1.32× |
| File bulk create | 5,000 | 5.220 ± 0.110 | 11.370 ± 0.608 | 0.46× |
| File bulk append | 5,000 | 3.451 ± 0.118 | 10.223 ± 0.602 | 0.34× |
| File small commits | 5,000 | 4.693 ± 0.323 | 33.173 ± 0.600 | 0.14× |
| File indexed update commit | 5,000 | 3.315 ± 0.152 | 10.596 ± 0.637 | 0.31× |
| File range delete commit | 5,000 | 3.086 ± 0.073 | 10.429 ± 0.503 | 0.30× |
| File update and delete rollback | 5,000 | 2.879 ± 0.026 | 2.386 ± 0.023 | 1.21× |
| File key hits and misses | 5,000 | 4.532 ± 0.121 | 2.739 ± 0.084 | 1.65× |
| File secondary index | 5,000 | 3.193 ± 0.083 | 2.606 ± 0.037 | 1.23× |
| File primary key ranges | 5,000 | 3.204 ± 0.067 | 2.505 ± 0.043 | 1.28× |
| File aggregate | 5,000 | 3.865 ± 0.052 | 2.605 ± 0.036 | 1.48× |
| File numeric filter | 5,000 | 4.021 ± 0.175 | 2.864 ± 0.146 | 1.40× |
| File text filter | 5,000 | 4.805 ± 0.114 | 2.997 ± 0.104 | 1.60× |
| File group by | 5,000 | 5.966 ± 0.203 | 2.943 ± 0.139 | 2.03× |
| File inner join | 5,000 | 3.634 ± 0.072 | 2.981 ± 0.100 | 1.22× |
| File sort with limit | 5,000 | 4.081 ± 0.136 | 3.057 ± 0.058 | 1.33× |
| File top 3 per team | 5,000 | 4.712 ± 0.132 | 2.939 ± 0.175 | 1.60× |
| File filtered aggregate | 5,000 | 3.553 ± 0.024 | 2.709 ± 0.081 | 1.31× |
| File date bucketing | 5,000 | 3.251 ± 0.039 | 2.587 ± 0.048 | 1.26× |
| File json extraction | 5,000 | 3.660 ± 0.045 | 2.661 ± 0.052 | 1.38× |
| File reopen and key hit | 5,000 | 2.551 ± 0.091 | 2.296 ± 0.050 | 1.11× |
| Memory bulk insert | 20,000 | 12.092 ± 0.049 | 7.816 ± 0.102 | 1.55× |
| File bulk create | 20,000 | 12.723 ± 0.059 | 16.606 ± 0.508 | 0.77× |
| File bulk append | 20,000 | 4.498 ± 0.313 | 11.610 ± 0.808 | 0.39× |
| File small commits | 20,000 | 4.560 ± 0.287 | 34.878 ± 0.917 | 0.13× |
| File indexed update commit | 20,000 | 3.713 ± 0.046 | 11.613 ± 0.864 | 0.32× |
| File range delete commit | 20,000 | 3.745 ± 0.186 | 11.380 ± 0.383 | 0.33× |
| File update and delete rollback | 20,000 | 3.200 ± 0.049 | 2.589 ± 0.058 | 1.24× |
| File key hits and misses | 20,000 | 4.657 ± 0.142 | 2.871 ± 0.095 | 1.62× |
| File secondary index | 20,000 | 4.145 ± 0.040 | 3.032 ± 0.026 | 1.37× |
| File primary key ranges | 20,000 | 3.210 ± 0.080 | 2.574 ± 0.045 | 1.25× |
| File aggregate | 20,000 | 7.294 ± 0.114 | 2.967 ± 0.059 | 2.46× |
| File numeric filter | 20,000 | 7.608 ± 0.054 | 3.632 ± 0.039 | 2.09× |
| File text filter | 20,000 | 9.911 ± 0.041 | 4.327 ± 0.051 | 2.29× |
| File group by | 20,000 | 16.651 ± 0.360 | 3.963 ± 0.192 | 4.20× |
| File inner join | 20,000 | 3.683 ± 0.109 | 2.897 ± 0.079 | 1.27× |
| File sort with limit | 20,000 | 6.845 ± 0.152 | 3.818 ± 0.286 | 1.79× |
| File top 3 per team | 20,000 | 10.026 ± 0.085 | 3.528 ± 0.141 | 2.84× |
| File filtered aggregate | 20,000 | 6.597 ± 0.031 | 3.112 ± 0.065 | 2.12× |
| File date bucketing | 20,000 | 5.148 ± 0.042 | 3.041 ± 0.067 | 1.69× |
| File json extraction | 20,000 | 6.623 ± 0.038 | 3.385 ± 0.077 | 1.96× |
| File reopen and key hit | 20,000 | 2.661 ± 0.062 | 2.398 ± 0.044 | 1.11× |
| Memory bulk insert | 100,000 | 56.508 ± 0.249 | 31.855 ± 0.255 | 1.77× |
| File bulk create | 100,000 | 58.098 ± 0.197 | 43.562 ± 0.263 | 1.33× |
| File bulk append | 100,000 | 7.439 ± 0.112 | 16.597 ± 0.433 | 0.45× |
| File small commits | 100,000 | 4.987 ± 0.200 | 41.691 ± 1.320 | 0.12× |
| File indexed update commit | 100,000 | 5.081 ± 0.184 | 16.243 ± 0.248 | 0.31× |
| File range delete commit | 100,000 | 5.117 ± 0.135 | 16.192 ± 0.626 | 0.32× |
| File update and delete rollback | 100,000 | 3.853 ± 0.062 | 3.217 ± 0.148 | 1.20× |
| File key hits and misses | 100,000 | 4.917 ± 0.158 | 3.169 ± 0.076 | 1.55× |
| File secondary index | 100,000 | 16.857 ± 0.079 | 5.324 ± 0.079 | 3.17× |
| File primary key ranges | 100,000 | 3.389 ± 0.062 | 2.795 ± 0.034 | 1.21× |
| File aggregate | 100,000 | 28.286 ± 0.373 | 5.651 ± 0.175 | 5.01× |
| File numeric filter | 100,000 | 31.196 ± 0.206 | 8.840 ± 0.102 | 3.53× |
| File text filter | 100,000 | 42.860 ± 0.242 | 11.725 ± 0.132 | 3.66× |
| File group by | 100,000 | 103.188 ± 1.701 | 9.019 ± 0.332 | 11.44× |
| File inner join | 100,000 | 3.516 ± 0.031 | 2.756 ± 0.023 | 1.28× |
| File sort with limit | 100,000 | 21.193 ± 0.112 | 6.167 ± 0.076 | 3.44× |
| File top 3 per team | 100,000 | 46.953 ± 0.168 | 6.065 ± 0.202 | 7.74× |
| File filtered aggregate | 100,000 | 30.394 ± 0.428 | 6.226 ± 0.234 | 4.88× |
| File date bucketing | 100,000 | 19.928 ± 0.249 | 5.561 ± 0.110 | 3.58× |
| File json extraction | 100,000 | 23.092 ± 0.246 | 7.493 ± 0.036 | 3.08× |
| File reopen and key hit | 100,000 | 2.815 ± 0.054 | 2.559 ± 0.057 | 1.10× |

## Steady-state SQL time

SQLite library 3.55.0 (`a5b51c3813d5`) and Blood SQLite (`1abd4f855ec2`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.326 ± 0.003 | 0.265 ± 0.003 | 1.23× |
| Secondary index | 1,000 | 0.080 ± 0.001 | 0.050 ± 0.001 | 1.60× |
| Primary key ranges | 1,000 | 0.217 ± 0.002 | 0.114 ± 0.002 | 1.90× |
| Aggregate | 1,000 | 0.232 ± 0.003 | 0.037 ± 0.001 | 6.28× |
| Numeric filter | 1,000 | 0.247 ± 0.001 | 0.061 ± 0.001 | 4.09× |
| Text filter | 1,000 | 0.368 ± 0.004 | 0.085 ± 0.001 | 4.35× |
| Group by | 1,000 | 0.564 ± 0.006 | 0.124 ± 0.005 | 4.56× |
| Inner join | 1,000 | 0.279 ± 0.002 | 0.136 ± 0.001 | 2.05× |
| Sort with limit | 1,000 | 0.333 ± 0.002 | 0.090 ± 0.001 | 3.71× |
| Top 3 per team | 1,000 | 0.337 ± 0.002 | 0.061 ± 0.002 | 5.48× |
| Filtered aggregate | 1,000 | 0.172 ± 0.001 | 0.048 ± 0.002 | 3.58× |
| Date bucketing | 1,000 | 0.128 ± 0.001 | 0.029 ± 0.002 | 4.48× |
| JSON extraction | 1,000 | 0.202 ± 0.003 | 0.032 ± 0.002 | 6.23× |
| Bulk append | 1,000 | 0.140 ± 0.001 | 0.055 ± 0.003 | 2.56× |
| Small commits | 1,000 | 0.036 ± 0.001 | 0.028 ± 0.002 | 1.28× |
| Indexed update commit | 1,000 | 0.071 ± 0.002 | 0.034 ± 0.002 | 2.12× |
| Range delete commit | 1,000 | 0.045 ± 0.002 | 0.029 ± 0.004 | 1.57× |
| Update and delete rollback | 1,000 | 0.047 ± 0.002 | 0.037 ± 0.005 | 1.27× |
| Key hits and misses | 5,000 | 0.341 ± 0.007 | 0.273 ± 0.003 | 1.25× |
| Secondary index | 5,000 | 0.274 ± 0.009 | 0.091 ± 0.004 | 3.00× |
| Primary key ranges | 5,000 | 0.230 ± 0.006 | 0.112 ± 0.002 | 2.05× |
| Aggregate | 5,000 | 1.142 ± 0.013 | 0.094 ± 0.002 | 12.15× |
| Numeric filter | 5,000 | 1.205 ± 0.004 | 0.174 ± 0.001 | 6.93× |
| Text filter | 5,000 | 1.801 ± 0.021 | 0.304 ± 0.009 | 5.92× |
| Group by | 5,000 | 2.954 ± 0.046 | 0.333 ± 0.021 | 8.87× |
| Inner join | 5,000 | 0.291 ± 0.009 | 0.133 ± 0.001 | 2.19× |
| Sort with limit | 5,000 | 1.017 ± 0.013 | 0.156 ± 0.002 | 6.54× |
| Top 3 per team | 5,000 | 1.660 ± 0.005 | 0.114 ± 0.003 | 14.61× |
| Filtered aggregate | 5,000 | 0.837 ± 0.006 | 0.097 ± 0.003 | 8.64× |
| Date bucketing | 5,000 | 0.598 ± 0.004 | 0.061 ± 0.002 | 9.79× |
| JSON extraction | 5,000 | 0.989 ± 0.009 | 0.104 ± 0.003 | 9.50× |
| Bulk append | 5,000 | 0.173 ± 0.004 | 0.044 ± 0.001 | 3.94× |
| Small commits | 5,000 | 0.050 ± 0.002 | 0.029 ± 0.002 | 1.72× |
| Indexed update commit | 5,000 | 0.139 ± 0.002 | 0.048 ± 0.002 | 2.91× |
| Range delete commit | 5,000 | 0.075 ± 0.001 | 0.028 ± 0.003 | 2.66× |
| Update and delete rollback | 5,000 | 0.046 ± 0.003 | 0.030 ± 0.003 | 1.53× |
| Key hits and misses | 20,000 | 0.364 ± 0.005 | 0.272 ± 0.003 | 1.34× |
| Secondary index | 20,000 | 1.018 ± 0.004 | 0.236 ± 0.003 | 4.32× |
| Primary key ranges | 20,000 | 0.245 ± 0.004 | 0.117 ± 0.002 | 2.10× |
| Aggregate | 20,000 | 4.604 ± 0.020 | 0.328 ± 0.003 | 14.03× |
| Numeric filter | 20,000 | 4.862 ± 0.014 | 0.648 ± 0.009 | 7.51× |
| Text filter | 20,000 | 7.284 ± 0.034 | 1.181 ± 0.011 | 6.17× |
| Group by | 20,000 | 14.047 ± 0.160 | 1.165 ± 0.077 | 12.06× |
| Inner join | 20,000 | 0.304 ± 0.003 | 0.139 ± 0.004 | 2.20× |
| Sort with limit | 20,000 | 3.407 ± 0.051 | 0.371 ± 0.007 | 9.19× |
| Top 3 per team | 20,000 | 6.896 ± 0.029 | 0.358 ± 0.005 | 19.24× |
| Filtered aggregate | 20,000 | 3.876 ± 0.009 | 0.336 ± 0.013 | 11.53× |
| Date bucketing | 20,000 | 2.467 ± 0.009 | 0.214 ± 0.003 | 11.51× |
| JSON extraction | 20,000 | 4.007 ± 0.039 | 0.390 ± 0.006 | 10.28× |
| Bulk append | 20,000 | 0.274 ± 0.007 | 0.051 ± 0.001 | 5.36× |
| Small commits | 20,000 | 0.059 ± 0.003 | 0.034 ± 0.002 | 1.73× |
| Indexed update commit | 20,000 | 0.167 ± 0.005 | 0.060 ± 0.002 | 2.76× |
| Range delete commit | 20,000 | 0.107 ± 0.005 | 0.044 ± 0.003 | 2.44× |
| Update and delete rollback | 20,000 | 0.057 ± 0.002 | 0.037 ± 0.005 | 1.54× |
| Key hits and misses | 100,000 | 0.375 ± 0.009 | 0.303 ± 0.004 | 1.24× |
| Secondary index | 100,000 | 5.064 ± 0.152 | 2.271 ± 0.090 | 2.23× |
| Primary key ranges | 100,000 | 0.253 ± 0.013 | 0.153 ± 0.011 | 1.65× |
| Aggregate | 100,000 | 23.364 ± 0.329 | 4.272 ± 0.096 | 5.47× |
| Numeric filter | 100,000 | 24.564 ± 0.200 | 5.703 ± 0.075 | 4.31× |
| Text filter | 100,000 | 37.028 ± 0.145 | 11.024 ± 0.070 | 3.36× |
| Group by | 100,000 | 95.607 ± 0.386 | 10.605 ± 0.294 | 9.02× |
| Inner join | 100,000 | 0.299 ± 0.006 | 0.153 ± 0.006 | 1.95× |
| Sort with limit | 100,000 | 16.212 ± 0.147 | 2.858 ± 0.005 | 5.67× |
| Top 3 per team | 100,000 | 41.990 ± 0.181 | 3.149 ± 0.120 | 13.34× |
| Filtered aggregate | 100,000 | 26.337 ± 0.453 | 3.574 ± 0.111 | 7.37× |
| Date bucketing | 100,000 | 16.091 ± 0.215 | 1.932 ± 0.046 | 8.33× |
| JSON extraction | 100,000 | 20.392 ± 0.138 | 2.395 ± 0.036 | 8.52× |
| Bulk append | 100,000 | 0.626 ± 0.013 | 0.346 ± 0.009 | 1.81× |
| Small commits | 100,000 | 0.060 ± 0.004 | 0.044 ± 0.001 | 1.37× |
| Indexed update commit | 100,000 | 0.217 ± 0.004 | 0.094 ± 0.005 | 2.30× |
| Range delete commit | 100,000 | 0.151 ± 0.006 | 0.121 ± 0.002 | 1.25× |
| Update and delete rollback | 100,000 | 0.070 ± 0.004 | 0.048 ± 0.001 | 1.46× |
