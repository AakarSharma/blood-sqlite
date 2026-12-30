# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `49330a482b7b` with a clean working tree.

## CLI wall time

SQLite CLI 3.53.4 (`7cb4106f0c7f`) and Blood SQLite (`1abd4f855ec2`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.621 ± 0.048 | 2.173 ± 0.070 | 1.21× |
| Memory bulk insert | 1,000 | 3.362 ± 0.020 | 2.488 ± 0.029 | 1.35× |
| File bulk create | 1,000 | 3.741 ± 0.077 | 10.579 ± 0.564 | 0.35× |
| File bulk append | 1,000 | 3.426 ± 0.042 | 10.224 ± 0.471 | 0.34× |
| File small commits | 1,000 | 4.849 ± 0.250 | 33.092 ± 1.095 | 0.15× |
| File indexed update commit | 1,000 | 3.410 ± 0.102 | 10.044 ± 0.408 | 0.34× |
| File range delete commit | 1,000 | 3.328 ± 0.127 | 10.502 ± 0.284 | 0.32× |
| File update and delete rollback | 1,000 | 3.135 ± 0.079 | 2.331 ± 0.043 | 1.34× |
| File key hits and misses | 1,000 | 4.672 ± 0.024 | 2.703 ± 0.036 | 1.73× |
| File secondary index | 1,000 | 3.066 ± 0.044 | 2.403 ± 0.028 | 1.28× |
| File primary key ranges | 1,000 | 3.455 ± 0.034 | 2.407 ± 0.041 | 1.44× |
| File aggregate | 1,000 | 3.181 ± 0.048 | 2.417 ± 0.055 | 1.32× |
| File numeric filter | 1,000 | 3.160 ± 0.064 | 2.439 ± 0.033 | 1.30× |
| File text filter | 1,000 | 3.317 ± 0.048 | 2.426 ± 0.043 | 1.37× |
| File group by | 1,000 | 3.650 ± 0.097 | 2.463 ± 0.070 | 1.48× |
| File inner join | 1,000 | 3.466 ± 0.031 | 2.447 ± 0.055 | 1.42× |
| File sort with limit | 1,000 | 3.311 ± 0.051 | 2.453 ± 0.033 | 1.35× |
| File top 3 per team | 1,000 | 3.293 ± 0.079 | 2.377 ± 0.033 | 1.39× |
| File filtered aggregate | 1,000 | 3.070 ± 0.017 | 2.354 ± 0.030 | 1.30× |
| File date bucketing | 1,000 | 2.961 ± 0.037 | 2.357 ± 0.035 | 1.26× |
| File json extraction | 1,000 | 3.094 ± 0.069 | 2.410 ± 0.048 | 1.28× |
| File reopen and key hit | 1,000 | 2.802 ± 0.030 | 2.295 ± 0.057 | 1.22× |
| Memory bulk insert | 5,000 | 5.558 ± 0.036 | 3.594 ± 0.066 | 1.55× |
| File bulk create | 5,000 | 6.042 ± 0.082 | 12.048 ± 0.131 | 0.50× |
| File bulk append | 5,000 | 3.764 ± 0.081 | 10.467 ± 0.793 | 0.36× |
| File small commits | 5,000 | 4.872 ± 0.207 | 32.467 ± 0.974 | 0.15× |
| File indexed update commit | 5,000 | 3.586 ± 0.080 | 10.437 ± 0.562 | 0.34× |
| File range delete commit | 5,000 | 3.449 ± 0.080 | 10.471 ± 0.438 | 0.33× |
| File update and delete rollback | 5,000 | 3.242 ± 0.047 | 2.385 ± 0.052 | 1.36× |
| File key hits and misses | 5,000 | 4.927 ± 0.079 | 2.802 ± 0.035 | 1.76× |
| File secondary index | 5,000 | 3.454 ± 0.025 | 2.520 ± 0.043 | 1.37× |
| File primary key ranges | 5,000 | 3.468 ± 0.042 | 2.495 ± 0.044 | 1.39× |
| File aggregate | 5,000 | 4.259 ± 0.055 | 2.462 ± 0.047 | 1.73× |
| File numeric filter | 5,000 | 4.195 ± 0.053 | 2.683 ± 0.015 | 1.56× |
| File text filter | 5,000 | 4.926 ± 0.021 | 2.788 ± 0.064 | 1.77× |
| File group by | 5,000 | 6.340 ± 0.085 | 2.808 ± 0.053 | 2.26× |
| File inner join | 5,000 | 3.513 ± 0.040 | 2.473 ± 0.043 | 1.42× |
| File sort with limit | 5,000 | 4.048 ± 0.051 | 2.612 ± 0.070 | 1.55× |
| File top 3 per team | 5,000 | 4.857 ± 0.039 | 2.557 ± 0.025 | 1.90× |
| File filtered aggregate | 5,000 | 3.877 ± 0.028 | 2.565 ± 0.063 | 1.51× |
| File date bucketing | 5,000 | 3.587 ± 0.015 | 2.507 ± 0.047 | 1.43× |
| File json extraction | 5,000 | 3.957 ± 0.026 | 2.596 ± 0.048 | 1.52× |
| File reopen and key hit | 5,000 | 2.817 ± 0.022 | 2.284 ± 0.045 | 1.23× |
| Memory bulk insert | 20,000 | 14.335 ± 0.086 | 7.893 ± 0.034 | 1.82× |
| File bulk create | 20,000 | 14.902 ± 0.119 | 16.936 ± 0.418 | 0.88× |
| File bulk append | 20,000 | 4.526 ± 0.146 | 11.852 ± 0.487 | 0.38× |
| File small commits | 20,000 | 4.670 ± 0.225 | 33.929 ± 1.293 | 0.14× |
| File indexed update commit | 20,000 | 4.002 ± 0.089 | 11.748 ± 0.276 | 0.34× |
| File range delete commit | 20,000 | 3.847 ± 0.152 | 11.939 ± 0.626 | 0.32× |
| File update and delete rollback | 20,000 | 4.266 ± 0.216 | 3.178 ± 0.269 | 1.34× |
| File key hits and misses | 20,000 | 5.268 ± 0.136 | 3.058 ± 0.104 | 1.72× |
| File secondary index | 20,000 | 4.739 ± 0.030 | 3.100 ± 0.115 | 1.53× |
| File primary key ranges | 20,000 | 3.648 ± 0.073 | 2.589 ± 0.048 | 1.41× |
| File aggregate | 20,000 | 8.547 ± 0.127 | 3.037 ± 0.077 | 2.81× |
| File numeric filter | 20,000 | 8.381 ± 0.081 | 3.720 ± 0.038 | 2.25× |
| File text filter | 20,000 | 11.200 ± 0.118 | 4.154 ± 0.051 | 2.70× |
| File group by | 20,000 | 18.233 ± 0.310 | 3.665 ± 0.108 | 4.98× |
| File inner join | 20,000 | 3.679 ± 0.028 | 2.606 ± 0.044 | 1.41× |
| File sort with limit | 20,000 | 6.958 ± 0.077 | 3.199 ± 0.081 | 2.18× |
| File top 3 per team | 20,000 | 11.355 ± 0.114 | 3.123 ± 0.090 | 3.64× |
| File filtered aggregate | 20,000 | 7.338 ± 0.070 | 3.116 ± 0.038 | 2.35× |
| File date bucketing | 20,000 | 6.002 ± 0.054 | 3.032 ± 0.057 | 1.98× |
| File json extraction | 20,000 | 7.644 ± 0.061 | 3.382 ± 0.064 | 2.26× |
| File reopen and key hit | 20,000 | 2.969 ± 0.042 | 2.438 ± 0.043 | 1.22× |
| Memory bulk insert | 100,000 | 67.065 ± 0.311 | 31.318 ± 0.258 | 2.14× |
| File bulk create | 100,000 | 68.609 ± 0.731 | 43.652 ± 0.643 | 1.57× |
| File bulk append | 100,000 | 7.873 ± 0.231 | 15.955 ± 0.425 | 0.49× |
| File small commits | 100,000 | 5.240 ± 0.208 | 41.424 ± 1.756 | 0.13× |
| File indexed update commit | 100,000 | 5.541 ± 0.139 | 16.242 ± 0.892 | 0.34× |
| File range delete commit | 100,000 | 5.523 ± 0.111 | 16.417 ± 0.295 | 0.34× |
| File update and delete rollback | 100,000 | 4.179 ± 0.155 | 3.162 ± 0.054 | 1.32× |
| File key hits and misses | 100,000 | 5.473 ± 0.109 | 3.192 ± 0.113 | 1.71× |
| File secondary index | 100,000 | 18.711 ± 0.099 | 5.313 ± 0.095 | 3.52× |
| File primary key ranges | 100,000 | 3.877 ± 0.044 | 2.852 ± 0.042 | 1.36× |
| File aggregate | 100,000 | 33.518 ± 0.270 | 5.554 ± 0.141 | 6.04× |
| File numeric filter | 100,000 | 33.691 ± 0.268 | 8.963 ± 0.144 | 3.76× |
| File text filter | 100,000 | 49.877 ± 0.685 | 12.718 ± 0.412 | 3.92× |
| File group by | 100,000 | 107.828 ± 1.072 | 9.043 ± 0.185 | 11.92× |
| File inner join | 100,000 | 3.946 ± 0.072 | 2.740 ± 0.082 | 1.44× |
| File sort with limit | 100,000 | 24.455 ± 0.366 | 6.126 ± 0.159 | 3.99× |
| File top 3 per team | 100,000 | 53.596 ± 0.569 | 6.372 ± 0.398 | 8.41× |
| File filtered aggregate | 100,000 | 32.873 ± 0.240 | 6.322 ± 0.253 | 5.20× |
| File date bucketing | 100,000 | 22.709 ± 0.473 | 5.758 ± 0.212 | 3.94× |
| File json extraction | 100,000 | 27.041 ± 0.298 | 7.439 ± 0.055 | 3.63× |
| File reopen and key hit | 100,000 | 3.177 ± 0.047 | 2.632 ± 0.043 | 1.21× |

## Steady-state SQL time

SQLite library 3.53.4 (`2ecda4b1df06`) and Blood SQLite (`1abd4f855ec2`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.380 ± 0.001 | 0.266 ± 0.002 | 1.43× |
| Secondary index | 1,000 | 0.085 ± 0.001 | 0.051 ± 0.002 | 1.67× |
| Primary key ranges | 1,000 | 0.234 ± 0.003 | 0.115 ± 0.002 | 2.05× |
| Aggregate | 1,000 | 0.277 ± 0.006 | 0.037 ± 0.002 | 7.43× |
| Numeric filter | 1,000 | 0.276 ± 0.002 | 0.061 ± 0.002 | 4.53× |
| Text filter | 1,000 | 0.427 ± 0.006 | 0.086 ± 0.002 | 4.97× |
| Group by | 1,000 | 0.635 ± 0.004 | 0.119 ± 0.002 | 5.35× |
| Inner join | 1,000 | 0.302 ± 0.001 | 0.140 ± 0.004 | 2.16× |
| Sort with limit | 1,000 | 0.367 ± 0.003 | 0.090 ± 0.002 | 4.07× |
| Top 3 per team | 1,000 | 0.402 ± 0.002 | 0.063 ± 0.004 | 6.41× |
| Filtered aggregate | 1,000 | 0.208 ± 0.001 | 0.057 ± 0.005 | 3.67× |
| Date bucketing | 1,000 | 0.150 ± 0.004 | 0.037 ± 0.002 | 4.03× |
| JSON extraction | 1,000 | 0.234 ± 0.005 | 0.037 ± 0.004 | 6.28× |
| Bulk append | 1,000 | 0.149 ± 0.001 | 0.055 ± 0.002 | 2.73× |
| Small commits | 1,000 | 0.037 ± 0.001 | 0.028 ± 0.002 | 1.30× |
| Indexed update commit | 1,000 | 0.072 ± 0.001 | 0.033 ± 0.002 | 2.18× |
| Range delete commit | 1,000 | 0.039 ± 0.001 | 0.022 ± 0.001 | 1.75× |
| Update and delete rollback | 1,000 | 0.038 ± 0.001 | 0.031 ± 0.003 | 1.21× |
| Key hits and misses | 5,000 | 0.392 ± 0.004 | 0.262 ± 0.002 | 1.50× |
| Secondary index | 5,000 | 0.278 ± 0.003 | 0.083 ± 0.002 | 3.37× |
| Primary key ranges | 5,000 | 0.249 ± 0.010 | 0.112 ± 0.001 | 2.23× |
| Aggregate | 5,000 | 1.367 ± 0.013 | 0.091 ± 0.001 | 14.98× |
| Numeric filter | 5,000 | 1.345 ± 0.014 | 0.174 ± 0.004 | 7.73× |
| Text filter | 5,000 | 2.074 ± 0.039 | 0.293 ± 0.001 | 7.07× |
| Group by | 5,000 | 3.260 ± 0.023 | 0.314 ± 0.008 | 10.40× |
| Inner join | 5,000 | 0.314 ± 0.011 | 0.133 ± 0.002 | 2.36× |
| Sort with limit | 5,000 | 1.169 ± 0.006 | 0.156 ± 0.003 | 7.51× |
| Top 3 per team | 5,000 | 2.010 ± 0.028 | 0.116 ± 0.004 | 17.36× |
| Filtered aggregate | 5,000 | 0.968 ± 0.007 | 0.101 ± 0.005 | 9.59× |
| Date bucketing | 5,000 | 0.686 ± 0.004 | 0.064 ± 0.002 | 10.72× |
| JSON extraction | 5,000 | 1.149 ± 0.018 | 0.104 ± 0.003 | 11.05× |
| Bulk append | 5,000 | 0.183 ± 0.003 | 0.045 ± 0.003 | 4.10× |
| Small commits | 5,000 | 0.047 ± 0.001 | 0.029 ± 0.002 | 1.61× |
| Indexed update commit | 5,000 | 0.143 ± 0.002 | 0.048 ± 0.003 | 2.98× |
| Range delete commit | 5,000 | 0.072 ± 0.000 | 0.028 ± 0.002 | 2.53× |
| Update and delete rollback | 5,000 | 0.044 ± 0.001 | 0.034 ± 0.004 | 1.28× |
| Key hits and misses | 20,000 | 0.426 ± 0.004 | 0.265 ± 0.002 | 1.61× |
| Secondary index | 20,000 | 1.075 ± 0.007 | 0.234 ± 0.003 | 4.60× |
| Primary key ranges | 20,000 | 0.271 ± 0.002 | 0.118 ± 0.003 | 2.30× |
| Aggregate | 20,000 | 5.551 ± 0.106 | 0.322 ± 0.004 | 17.25× |
| Numeric filter | 20,000 | 5.379 ± 0.038 | 0.639 ± 0.003 | 8.41× |
| Text filter | 20,000 | 8.445 ± 0.114 | 1.181 ± 0.010 | 7.15× |
| Group by | 20,000 | 15.099 ± 0.060 | 1.097 ± 0.012 | 13.77× |
| Inner join | 20,000 | 0.332 ± 0.006 | 0.139 ± 0.002 | 2.38× |
| Sort with limit | 20,000 | 4.055 ± 0.058 | 0.365 ± 0.009 | 11.10× |
| Top 3 per team | 20,000 | 8.409 ± 0.043 | 0.358 ± 0.009 | 23.52× |
| Filtered aggregate | 20,000 | 4.390 ± 0.014 | 0.334 ± 0.006 | 13.15× |
| Date bucketing | 20,000 | 2.853 ± 0.024 | 0.215 ± 0.005 | 13.25× |
| JSON extraction | 20,000 | 4.699 ± 0.041 | 0.393 ± 0.005 | 11.95× |
| Bulk append | 20,000 | 0.292 ± 0.007 | 0.052 ± 0.002 | 5.63× |
| Small commits | 20,000 | 0.062 ± 0.002 | 0.036 ± 0.003 | 1.75× |
| Indexed update commit | 20,000 | 0.175 ± 0.005 | 0.060 ± 0.003 | 2.94× |
| Range delete commit | 20,000 | 0.107 ± 0.001 | 0.044 ± 0.003 | 2.44× |
| Update and delete rollback | 20,000 | 0.053 ± 0.001 | 0.037 ± 0.004 | 1.44× |
| Key hits and misses | 100,000 | 0.434 ± 0.005 | 0.313 ± 0.011 | 1.39× |
| Secondary index | 100,000 | 5.626 ± 0.043 | 2.239 ± 0.067 | 2.51× |
| Primary key ranges | 100,000 | 0.259 ± 0.006 | 0.143 ± 0.005 | 1.81× |
| Aggregate | 100,000 | 27.581 ± 0.326 | 4.292 ± 0.042 | 6.43× |
| Numeric filter | 100,000 | 27.515 ± 0.146 | 5.750 ± 0.101 | 4.79× |
| Text filter | 100,000 | 43.142 ± 0.316 | 11.151 ± 0.125 | 3.87× |
| Group by | 100,000 | 102.096 ± 1.406 | 10.317 ± 0.066 | 9.90× |
| Inner join | 100,000 | 0.325 ± 0.009 | 0.154 ± 0.007 | 2.11× |
| Sort with limit | 100,000 | 19.035 ± 0.296 | 2.846 ± 0.007 | 6.69× |
| Top 3 per team | 100,000 | 50.532 ± 0.458 | 3.156 ± 0.090 | 16.01× |
| Filtered aggregate | 100,000 | 28.224 ± 0.221 | 3.485 ± 0.068 | 8.10× |
| Date bucketing | 100,000 | 17.660 ± 0.169 | 2.036 ± 0.022 | 8.67× |
| JSON extraction | 100,000 | 23.666 ± 0.194 | 2.367 ± 0.057 | 10.00× |
| Bulk append | 100,000 | 0.683 ± 0.013 | 0.366 ± 0.006 | 1.86× |
| Small commits | 100,000 | 0.064 ± 0.004 | 0.046 ± 0.002 | 1.37× |
| Indexed update commit | 100,000 | 0.223 ± 0.008 | 0.105 ± 0.006 | 2.11× |
| Range delete commit | 100,000 | 0.148 ± 0.004 | 0.115 ± 0.003 | 1.29× |
| Update and delete rollback | 100,000 | 0.062 ± 0.002 | 0.049 ± 0.002 | 1.28× |
