# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `49330a482b7b` with a clean working tree.

## CLI wall time

SQLite CLI 3.51.0 (`96f2e9df7e30`) and Blood SQLite (`1abd4f855ec2`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.747 ± 0.099 | 2.151 ± 0.059 | 1.28× |
| Memory bulk insert | 1,000 | 3.378 ± 0.171 | 2.485 ± 0.041 | 1.36× |
| File bulk create | 1,000 | 3.850 ± 0.101 | 10.405 ± 0.372 | 0.37× |
| File bulk append | 1,000 | 3.630 ± 0.217 | 10.255 ± 0.519 | 0.35× |
| File small commits | 1,000 | 4.655 ± 0.349 | 33.348 ± 0.506 | 0.14× |
| File indexed update commit | 1,000 | 3.282 ± 0.058 | 10.144 ± 0.336 | 0.32× |
| File range delete commit | 1,000 | 3.250 ± 0.056 | 10.394 ± 0.417 | 0.31× |
| File update and delete rollback | 1,000 | 3.048 ± 0.077 | 2.446 ± 0.046 | 1.25× |
| File key hits and misses | 1,000 | 5.349 ± 0.263 | 2.825 ± 0.082 | 1.89× |
| File secondary index | 1,000 | 3.271 ± 0.095 | 2.545 ± 0.075 | 1.29× |
| File primary key ranges | 1,000 | 3.589 ± 0.158 | 2.462 ± 0.079 | 1.46× |
| File aggregate | 1,000 | 3.411 ± 0.172 | 2.414 ± 0.079 | 1.41× |
| File numeric filter | 1,000 | 3.278 ± 0.127 | 2.484 ± 0.070 | 1.32× |
| File text filter | 1,000 | 3.553 ± 0.190 | 2.501 ± 0.056 | 1.42× |
| File group by | 1,000 | 3.858 ± 0.358 | 2.569 ± 0.025 | 1.50× |
| File inner join | 1,000 | 3.668 ± 0.142 | 2.472 ± 0.049 | 1.48× |
| File sort with limit | 1,000 | 3.403 ± 0.066 | 2.533 ± 0.029 | 1.34× |
| File top 3 per team | 1,000 | 3.358 ± 0.124 | 2.495 ± 0.038 | 1.35× |
| File filtered aggregate | 1,000 | 3.669 ± 0.324 | 2.667 ± 0.101 | 1.38× |
| File date bucketing | 1,000 | 3.526 ± 0.193 | 2.970 ± 0.120 | 1.19× |
| File json extraction | 1,000 | 3.989 ± 0.387 | 2.825 ± 0.205 | 1.41× |
| File reopen and key hit | 1,000 | 2.998 ± 0.182 | 2.391 ± 0.075 | 1.25× |
| Memory bulk insert | 5,000 | 5.723 ± 0.141 | 3.568 ± 0.042 | 1.60× |
| File bulk create | 5,000 | 6.219 ± 0.224 | 12.279 ± 0.529 | 0.51× |
| File bulk append | 5,000 | 3.655 ± 0.072 | 10.311 ± 0.380 | 0.35× |
| File small commits | 5,000 | 4.682 ± 0.168 | 33.453 ± 0.745 | 0.14× |
| File indexed update commit | 5,000 | 3.751 ± 0.107 | 10.630 ± 0.746 | 0.35× |
| File range delete commit | 5,000 | 3.771 ± 0.220 | 10.456 ± 0.287 | 0.36× |
| File update and delete rollback | 5,000 | 3.463 ± 0.102 | 2.568 ± 0.039 | 1.35× |
| File key hits and misses | 5,000 | 5.665 ± 0.352 | 2.974 ± 0.068 | 1.90× |
| File secondary index | 5,000 | 3.853 ± 0.136 | 2.710 ± 0.120 | 1.42× |
| File primary key ranges | 5,000 | 3.704 ± 0.105 | 2.573 ± 0.050 | 1.44× |
| File aggregate | 5,000 | 4.554 ± 0.157 | 2.599 ± 0.100 | 1.75× |
| File numeric filter | 5,000 | 4.416 ± 0.150 | 2.772 ± 0.065 | 1.59× |
| File text filter | 5,000 | 5.253 ± 0.226 | 2.818 ± 0.012 | 1.86× |
| File group by | 5,000 | 6.341 ± 0.211 | 2.795 ± 0.103 | 2.27× |
| File inner join | 5,000 | 3.684 ± 0.215 | 2.573 ± 0.099 | 1.43× |
| File sort with limit | 5,000 | 4.283 ± 0.165 | 2.683 ± 0.082 | 1.60× |
| File top 3 per team | 5,000 | 5.118 ± 0.265 | 2.580 ± 0.089 | 1.98× |
| File filtered aggregate | 5,000 | 4.060 ± 0.248 | 2.580 ± 0.027 | 1.57× |
| File date bucketing | 5,000 | 3.692 ± 0.196 | 2.496 ± 0.041 | 1.48× |
| File json extraction | 5,000 | 4.265 ± 0.155 | 2.656 ± 0.075 | 1.61× |
| File reopen and key hit | 5,000 | 2.968 ± 0.184 | 2.446 ± 0.054 | 1.21× |
| Memory bulk insert | 20,000 | 14.632 ± 0.187 | 7.920 ± 0.091 | 1.85× |
| File bulk create | 20,000 | 16.246 ± 0.458 | 17.110 ± 0.643 | 0.95× |
| File bulk append | 20,000 | 6.542 ± 0.232 | 11.846 ± 0.541 | 0.55× |
| File small commits | 20,000 | 5.290 ± 0.343 | 37.086 ± 2.677 | 0.14× |
| File indexed update commit | 20,000 | 4.228 ± 0.165 | 11.521 ± 0.654 | 0.37× |
| File range delete commit | 20,000 | 4.279 ± 0.167 | 11.951 ± 0.710 | 0.36× |
| File update and delete rollback | 20,000 | 3.860 ± 0.132 | 2.674 ± 0.038 | 1.44× |
| File key hits and misses | 20,000 | 5.948 ± 0.312 | 3.096 ± 0.077 | 1.92× |
| File secondary index | 20,000 | 5.382 ± 0.157 | 3.214 ± 0.074 | 1.67× |
| File primary key ranges | 20,000 | 4.119 ± 0.361 | 2.862 ± 0.123 | 1.44× |
| File aggregate | 20,000 | 9.818 ± 0.165 | 3.179 ± 0.188 | 3.09× |
| File numeric filter | 20,000 | 8.944 ± 0.266 | 3.712 ± 0.076 | 2.41× |
| File text filter | 20,000 | 12.130 ± 0.419 | 4.303 ± 0.064 | 2.82× |
| File group by | 20,000 | 18.776 ± 0.388 | 3.769 ± 0.152 | 4.98× |
| File inner join | 20,000 | 3.846 ± 0.164 | 2.573 ± 0.064 | 1.49× |
| File sort with limit | 20,000 | 7.742 ± 0.551 | 3.448 ± 0.244 | 2.25× |
| File top 3 per team | 20,000 | 12.941 ± 0.231 | 4.017 ± 0.205 | 3.22× |
| File filtered aggregate | 20,000 | 8.710 ± 0.448 | 3.694 ± 0.315 | 2.36× |
| File date bucketing | 20,000 | 6.186 ± 0.074 | 3.127 ± 0.131 | 1.98× |
| File json extraction | 20,000 | 8.299 ± 0.314 | 3.448 ± 0.072 | 2.41× |
| File reopen and key hit | 20,000 | 3.077 ± 0.246 | 2.449 ± 0.063 | 1.26× |
| Memory bulk insert | 100,000 | 66.219 ± 0.491 | 31.707 ± 0.378 | 2.09× |
| File bulk create | 100,000 | 67.298 ± 1.070 | 43.635 ± 1.126 | 1.54× |
| File bulk append | 100,000 | 11.251 ± 1.893 | 16.835 ± 1.090 | 0.67× |
| File small commits | 100,000 | 5.876 ± 0.124 | 43.912 ± 1.457 | 0.13× |
| File indexed update commit | 100,000 | 6.162 ± 0.221 | 16.165 ± 0.888 | 0.38× |
| File range delete commit | 100,000 | 5.830 ± 0.168 | 16.043 ± 0.930 | 0.36× |
| File update and delete rollback | 100,000 | 4.925 ± 0.092 | 3.564 ± 0.157 | 1.38× |
| File key hits and misses | 100,000 | 6.262 ± 0.223 | 3.373 ± 0.113 | 1.86× |
| File secondary index | 100,000 | 13.477 ± 0.142 | 5.529 ± 0.069 | 2.44× |
| File primary key ranges | 100,000 | 4.419 ± 0.231 | 2.924 ± 0.110 | 1.51× |
| File aggregate | 100,000 | 35.716 ± 0.606 | 6.411 ± 0.384 | 5.57× |
| File numeric filter | 100,000 | 32.865 ± 0.268 | 9.360 ± 0.276 | 3.51× |
| File text filter | 100,000 | 47.894 ± 0.433 | 11.997 ± 0.238 | 3.99× |
| File group by | 100,000 | 93.173 ± 0.553 | 8.895 ± 0.262 | 10.47× |
| File inner join | 100,000 | 4.510 ± 0.156 | 2.993 ± 0.098 | 1.51× |
| File sort with limit | 100,000 | 23.983 ± 0.339 | 6.394 ± 0.264 | 3.75× |
| File top 3 per team | 100,000 | 51.299 ± 0.130 | 6.145 ± 0.266 | 8.35× |
| File filtered aggregate | 100,000 | 30.072 ± 0.320 | 6.454 ± 0.267 | 4.66× |
| File date bucketing | 100,000 | 19.614 ± 0.144 | 5.492 ± 0.101 | 3.57× |
| File json extraction | 100,000 | 28.720 ± 0.310 | 7.603 ± 0.137 | 3.78× |
| File reopen and key hit | 100,000 | 3.552 ± 0.159 | 2.670 ± 0.046 | 1.33× |

## Steady-state SQL time

SQLite library 3.51.0 (`effafafbeea4`) and Blood SQLite (`1abd4f855ec2`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.425 ± 0.003 | 0.267 ± 0.003 | 1.59× |
| Secondary index | 1,000 | 0.081 ± 0.002 | 0.051 ± 0.002 | 1.60× |
| Primary key ranges | 1,000 | 0.173 ± 0.003 | 0.116 ± 0.003 | 1.50× |
| Aggregate | 1,000 | 0.244 ± 0.003 | 0.038 ± 0.002 | 6.51× |
| Numeric filter | 1,000 | 0.263 ± 0.004 | 0.061 ± 0.002 | 4.31× |
| Text filter | 1,000 | 0.379 ± 0.004 | 0.085 ± 0.002 | 4.48× |
| Group by | 1,000 | 0.601 ± 0.009 | 0.121 ± 0.004 | 4.98× |
| Inner join | 1,000 | 0.241 ± 0.005 | 0.138 ± 0.002 | 1.75× |
| Sort with limit | 1,000 | 0.366 ± 0.011 | 0.090 ± 0.002 | 4.08× |
| Top 3 per team | 1,000 | 0.371 ± 0.005 | 0.060 ± 0.002 | 6.14× |
| Filtered aggregate | 1,000 | 0.186 ± 0.002 | 0.049 ± 0.002 | 3.79× |
| Date bucketing | 1,000 | 0.134 ± 0.004 | 0.033 ± 0.005 | 4.10× |
| JSON extraction | 1,000 | 0.220 ± 0.002 | 0.034 ± 0.002 | 6.55× |
| Bulk append | 1,000 | 0.137 ± 0.003 | 0.054 ± 0.003 | 2.52× |
| Small commits | 1,000 | 0.040 ± 0.003 | 0.032 ± 0.004 | 1.23× |
| Indexed update commit | 1,000 | 0.072 ± 0.003 | 0.043 ± 0.002 | 1.68× |
| Range delete commit | 1,000 | 0.041 ± 0.003 | 0.027 ± 0.004 | 1.48× |
| Update and delete rollback | 1,000 | 0.032 ± 0.002 | 0.030 ± 0.002 | 1.06× |
| Key hits and misses | 5,000 | 0.437 ± 0.007 | 0.265 ± 0.001 | 1.65× |
| Secondary index | 5,000 | 0.241 ± 0.002 | 0.082 ± 0.002 | 2.93× |
| Primary key ranges | 5,000 | 0.182 ± 0.003 | 0.114 ± 0.003 | 1.60× |
| Aggregate | 5,000 | 1.254 ± 0.021 | 0.093 ± 0.003 | 13.51× |
| Numeric filter | 5,000 | 1.294 ± 0.027 | 0.175 ± 0.004 | 7.40× |
| Text filter | 5,000 | 1.885 ± 0.032 | 0.296 ± 0.005 | 6.38× |
| Group by | 5,000 | 3.116 ± 0.052 | 0.311 ± 0.007 | 10.03× |
| Inner join | 5,000 | 0.254 ± 0.009 | 0.135 ± 0.002 | 1.87× |
| Sort with limit | 5,000 | 1.139 ± 0.015 | 0.163 ± 0.007 | 6.99× |
| Top 3 per team | 5,000 | 1.823 ± 0.025 | 0.118 ± 0.005 | 15.45× |
| Filtered aggregate | 5,000 | 0.916 ± 0.009 | 0.101 ± 0.004 | 9.10× |
| Date bucketing | 5,000 | 0.626 ± 0.009 | 0.063 ± 0.003 | 9.99× |
| JSON extraction | 5,000 | 1.048 ± 0.009 | 0.104 ± 0.003 | 10.10× |
| Bulk append | 5,000 | 0.168 ± 0.005 | 0.047 ± 0.001 | 3.60× |
| Small commits | 5,000 | 0.043 ± 0.002 | 0.030 ± 0.003 | 1.47× |
| Indexed update commit | 5,000 | 0.136 ± 0.004 | 0.048 ± 0.003 | 2.80× |
| Range delete commit | 5,000 | 0.071 ± 0.004 | 0.028 ± 0.002 | 2.56× |
| Update and delete rollback | 5,000 | 0.040 ± 0.002 | 0.030 ± 0.003 | 1.30× |
| Key hits and misses | 20,000 | 0.460 ± 0.003 | 0.266 ± 0.003 | 1.73× |
| Secondary index | 20,000 | 0.968 ± 0.012 | 0.237 ± 0.006 | 4.08× |
| Primary key ranges | 20,000 | 0.200 ± 0.008 | 0.118 ± 0.005 | 1.70× |
| Aggregate | 20,000 | 5.037 ± 0.069 | 0.326 ± 0.005 | 15.46× |
| Numeric filter | 20,000 | 5.311 ± 0.069 | 0.637 ± 0.003 | 8.34× |
| Text filter | 20,000 | 7.596 ± 0.043 | 1.171 ± 0.008 | 6.49× |
| Group by | 20,000 | 14.526 ± 0.078 | 1.178 ± 0.085 | 12.34× |
| Inner join | 20,000 | 0.258 ± 0.008 | 0.137 ± 0.003 | 1.88× |
| Sort with limit | 20,000 | 3.767 ± 0.025 | 0.367 ± 0.004 | 10.26× |
| Top 3 per team | 20,000 | 7.637 ± 0.071 | 0.365 ± 0.007 | 20.95× |
| Filtered aggregate | 20,000 | 4.181 ± 0.029 | 0.338 ± 0.012 | 12.36× |
| Date bucketing | 20,000 | 2.639 ± 0.029 | 0.215 ± 0.003 | 12.28× |
| JSON extraction | 20,000 | 4.285 ± 0.064 | 0.393 ± 0.004 | 10.91× |
| Bulk append | 20,000 | 0.267 ± 0.006 | 0.052 ± 0.003 | 5.17× |
| Small commits | 20,000 | 0.060 ± 0.003 | 0.036 ± 0.002 | 1.65× |
| Indexed update commit | 20,000 | 0.160 ± 0.004 | 0.059 ± 0.004 | 2.71× |
| Range delete commit | 20,000 | 0.094 ± 0.003 | 0.043 ± 0.004 | 2.17× |
| Update and delete rollback | 20,000 | 0.049 ± 0.004 | 0.038 ± 0.003 | 1.28× |
| Key hits and misses | 100,000 | 0.481 ± 0.004 | 0.302 ± 0.006 | 1.59× |
| Secondary index | 100,000 | 5.138 ± 0.017 | 2.393 ± 0.063 | 2.15× |
| Primary key ranges | 100,000 | 0.206 ± 0.006 | 0.152 ± 0.006 | 1.36× |
| Aggregate | 100,000 | 25.890 ± 0.171 | 4.253 ± 0.064 | 6.09× |
| Numeric filter | 100,000 | 26.386 ± 0.247 | 5.708 ± 0.099 | 4.62× |
| Text filter | 100,000 | 38.351 ± 0.144 | 11.208 ± 0.229 | 3.42× |
| Group by | 100,000 | 85.359 ± 1.084 | 10.368 ± 0.086 | 8.23× |
| Inner join | 100,000 | 0.266 ± 0.004 | 0.152 ± 0.005 | 1.75× |
| Sort with limit | 100,000 | 17.809 ± 0.234 | 2.873 ± 0.052 | 6.20× |
| Top 3 per team | 100,000 | 42.421 ± 0.228 | 3.060 ± 0.082 | 13.86× |
| Filtered aggregate | 100,000 | 23.943 ± 0.121 | 3.639 ± 0.093 | 6.58× |
| Date bucketing | 100,000 | 13.675 ± 0.092 | 1.908 ± 0.019 | 7.17× |
| JSON extraction | 100,000 | 21.453 ± 0.088 | 2.383 ± 0.033 | 9.00× |
| Bulk append | 100,000 | 0.651 ± 0.019 | 0.378 ± 0.016 | 1.72× |
| Small commits | 100,000 | 0.060 ± 0.002 | 0.045 ± 0.001 | 1.33× |
| Indexed update commit | 100,000 | 0.215 ± 0.007 | 0.093 ± 0.002 | 2.32× |
| Range delete commit | 100,000 | 0.144 ± 0.004 | 0.133 ± 0.011 | 1.08× |
| Update and delete rollback | 100,000 | 0.060 ± 0.002 | 0.049 ± 0.001 | 1.23× |
