# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fe9dd531e307` with a clean working tree.

## CLI wall time

SQLite CLI 3.53.4 (`7cb4106f0c7f`) and Blood SQLite (`f4669a401c9a`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.549 ± 0.029 | 2.060 ± 0.039 | 1.24× |
| Memory bulk insert | 1,000 | 3.258 ± 0.024 | 2.320 ± 0.042 | 1.40× |
| File bulk create | 1,000 | 3.692 ± 0.092 | 10.591 ± 0.113 | 0.35× |
| File bulk append | 1,000 | 3.407 ± 0.116 | 10.433 ± 0.339 | 0.33× |
| File small commits | 1,000 | 4.523 ± 0.161 | 33.175 ± 0.723 | 0.14× |
| File indexed update commit | 1,000 | 3.282 ± 0.060 | 10.368 ± 0.147 | 0.32× |
| File range delete commit | 1,000 | 3.208 ± 0.168 | 10.247 ± 0.393 | 0.31× |
| File update and delete rollback | 1,000 | 3.022 ± 0.056 | 2.322 ± 0.052 | 1.30× |
| File key hits and misses | 1,000 | 4.609 ± 0.086 | 2.664 ± 0.037 | 1.73× |
| File secondary index | 1,000 | 3.013 ± 0.015 | 2.305 ± 0.034 | 1.31× |
| File primary key ranges | 1,000 | 3.313 ± 0.046 | 2.302 ± 0.045 | 1.44× |
| File aggregate | 1,000 | 3.041 ± 0.031 | 2.308 ± 0.024 | 1.32× |
| File numeric filter | 1,000 | 3.069 ± 0.015 | 2.308 ± 0.023 | 1.33× |
| File text filter | 1,000 | 3.236 ± 0.040 | 2.349 ± 0.026 | 1.38× |
| File group by | 1,000 | 3.484 ± 0.040 | 2.357 ± 0.031 | 1.48× |
| File inner join | 1,000 | 3.421 ± 0.028 | 2.277 ± 0.036 | 1.50× |
| File sort with limit | 1,000 | 3.147 ± 0.032 | 2.353 ± 0.057 | 1.34× |
| File top 3 per team | 1,000 | 3.193 ± 0.036 | 2.306 ± 0.030 | 1.38× |
| File filtered aggregate | 1,000 | 2.989 ± 0.024 | 2.317 ± 0.011 | 1.29× |
| File date bucketing | 1,000 | 2.913 ± 0.030 | 2.268 ± 0.054 | 1.28× |
| File json extraction | 1,000 | 2.945 ± 0.033 | 2.233 ± 0.058 | 1.32× |
| File reopen and key hit | 1,000 | 2.719 ± 0.032 | 2.190 ± 0.033 | 1.24× |
| Memory bulk insert | 5,000 | 5.477 ± 0.072 | 3.454 ± 0.026 | 1.59× |
| File bulk create | 5,000 | 5.825 ± 0.064 | 11.486 ± 0.146 | 0.51× |
| File bulk append | 5,000 | 3.629 ± 0.049 | 10.799 ± 0.529 | 0.34× |
| File small commits | 5,000 | 4.396 ± 0.196 | 32.205 ± 0.771 | 0.14× |
| File indexed update commit | 5,000 | 3.421 ± 0.044 | 10.851 ± 0.283 | 0.32× |
| File range delete commit | 5,000 | 3.250 ± 0.072 | 9.673 ± 0.567 | 0.34× |
| File update and delete rollback | 5,000 | 3.142 ± 0.041 | 2.512 ± 0.068 | 1.25× |
| File key hits and misses | 5,000 | 4.724 ± 0.093 | 2.710 ± 0.059 | 1.74× |
| File secondary index | 5,000 | 3.379 ± 0.047 | 2.475 ± 0.044 | 1.37× |
| File primary key ranges | 5,000 | 3.399 ± 0.029 | 2.417 ± 0.048 | 1.41× |
| File aggregate | 5,000 | 4.231 ± 0.074 | 2.407 ± 0.035 | 1.76× |
| File numeric filter | 5,000 | 4.177 ± 0.034 | 2.610 ± 0.029 | 1.60× |
| File text filter | 5,000 | 4.860 ± 0.080 | 2.781 ± 0.032 | 1.75× |
| File group by | 5,000 | 6.127 ± 0.044 | 2.637 ± 0.028 | 2.32× |
| File inner join | 5,000 | 3.455 ± 0.042 | 2.405 ± 0.036 | 1.44× |
| File sort with limit | 5,000 | 4.022 ± 0.042 | 2.585 ± 0.035 | 1.56× |
| File top 3 per team | 5,000 | 4.834 ± 0.047 | 2.535 ± 0.029 | 1.91× |
| File filtered aggregate | 5,000 | 3.780 ± 0.058 | 2.474 ± 0.022 | 1.53× |
| File date bucketing | 5,000 | 3.527 ± 0.021 | 2.522 ± 0.091 | 1.40× |
| File json extraction | 5,000 | 3.925 ± 0.029 | 2.571 ± 0.025 | 1.53× |
| File reopen and key hit | 5,000 | 2.773 ± 0.031 | 2.219 ± 0.026 | 1.25× |
| Memory bulk insert | 20,000 | 14.603 ± 0.071 | 7.937 ± 0.064 | 1.84× |
| File bulk create | 20,000 | 14.863 ± 0.144 | 16.174 ± 0.329 | 0.92× |
| File bulk append | 20,000 | 4.192 ± 0.048 | 11.160 ± 0.230 | 0.38× |
| File small commits | 20,000 | 4.741 ± 0.277 | 34.249 ± 1.173 | 0.14× |
| File indexed update commit | 20,000 | 3.793 ± 0.109 | 11.506 ± 0.694 | 0.33× |
| File range delete commit | 20,000 | 3.704 ± 0.100 | 10.578 ± 0.506 | 0.35× |
| File update and delete rollback | 20,000 | 3.320 ± 0.121 | 2.969 ± 0.050 | 1.12× |
| File key hits and misses | 20,000 | 5.240 ± 0.242 | 2.947 ± 0.208 | 1.78× |
| File secondary index | 20,000 | 4.734 ± 0.102 | 2.993 ± 0.049 | 1.58× |
| File primary key ranges | 20,000 | 3.592 ± 0.088 | 2.578 ± 0.078 | 1.39× |
| File aggregate | 20,000 | 8.715 ± 0.198 | 3.047 ± 0.032 | 2.86× |
| File numeric filter | 20,000 | 8.806 ± 0.126 | 4.023 ± 0.091 | 2.19× |
| File text filter | 20,000 | 11.372 ± 0.102 | 4.324 ± 0.033 | 2.63× |
| File group by | 20,000 | 18.182 ± 0.092 | 3.652 ± 0.064 | 4.98× |
| File inner join | 20,000 | 3.616 ± 0.039 | 2.503 ± 0.087 | 1.44× |
| File sort with limit | 20,000 | 7.006 ± 0.079 | 3.396 ± 0.061 | 2.06× |
| File top 3 per team | 20,000 | 11.286 ± 0.051 | 3.207 ± 0.075 | 3.52× |
| File filtered aggregate | 20,000 | 7.387 ± 0.029 | 3.177 ± 0.053 | 2.33× |
| File date bucketing | 20,000 | 5.887 ± 0.093 | 2.980 ± 0.063 | 1.98× |
| File json extraction | 20,000 | 7.660 ± 0.050 | 3.457 ± 0.037 | 2.22× |
| File reopen and key hit | 20,000 | 2.883 ± 0.084 | 2.283 ± 0.057 | 1.26× |
| Memory bulk insert | 100,000 | 69.423 ± 1.395 | 32.440 ± 0.550 | 2.14× |
| File bulk create | 100,000 | 68.791 ± 0.546 | 44.109 ± 0.601 | 1.56× |
| File bulk append | 100,000 | 7.543 ± 0.207 | 16.395 ± 0.729 | 0.46× |
| File small commits | 100,000 | 5.162 ± 0.157 | 41.796 ± 1.400 | 0.12× |
| File indexed update commit | 100,000 | 5.134 ± 0.119 | 15.868 ± 0.648 | 0.32× |
| File range delete commit | 100,000 | 5.046 ± 0.162 | 16.131 ± 0.649 | 0.31× |
| File update and delete rollback | 100,000 | 4.155 ± 0.074 | 5.544 ± 0.157 | 0.75× |
| File key hits and misses | 100,000 | 5.193 ± 0.050 | 3.037 ± 0.052 | 1.71× |
| File secondary index | 100,000 | 18.560 ± 0.109 | 5.302 ± 0.091 | 3.50× |
| File primary key ranges | 100,000 | 3.724 ± 0.055 | 2.687 ± 0.035 | 1.39× |
| File aggregate | 100,000 | 33.579 ± 0.256 | 5.793 ± 0.099 | 5.80× |
| File numeric filter | 100,000 | 33.973 ± 0.102 | 9.357 ± 0.185 | 3.63× |
| File text filter | 100,000 | 48.794 ± 0.782 | 12.187 ± 0.155 | 4.00× |
| File group by | 100,000 | 109.006 ± 1.976 | 9.640 ± 0.230 | 11.31× |
| File inner join | 100,000 | 3.828 ± 0.033 | 2.706 ± 0.048 | 1.41× |
| File sort with limit | 100,000 | 23.931 ± 0.270 | 7.574 ± 0.159 | 3.16× |
| File top 3 per team | 100,000 | 54.163 ± 0.410 | 6.519 ± 0.178 | 8.31× |
| File filtered aggregate | 100,000 | 32.933 ± 0.096 | 6.569 ± 0.220 | 5.01× |
| File date bucketing | 100,000 | 21.779 ± 0.141 | 5.876 ± 0.101 | 3.71× |
| File json extraction | 100,000 | 27.179 ± 0.044 | 8.558 ± 0.278 | 3.18× |
| File reopen and key hit | 100,000 | 3.061 ± 0.117 | 2.513 ± 0.082 | 1.22× |

## Steady-state SQL time

SQLite library 3.53.4 (`2ecda4b1df06`) and Blood SQLite (`f4669a401c9a`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.384 ± 0.004 | 0.263 ± 0.003 | 1.46× |
| Secondary index | 1,000 | 0.086 ± 0.001 | 0.049 ± 0.001 | 1.76× |
| Primary key ranges | 1,000 | 0.238 ± 0.005 | 0.115 ± 0.001 | 2.07× |
| Aggregate | 1,000 | 0.278 ± 0.004 | 0.038 ± 0.001 | 7.38× |
| Numeric filter | 1,000 | 0.276 ± 0.004 | 0.061 ± 0.002 | 4.51× |
| Text filter | 1,000 | 0.428 ± 0.005 | 0.085 ± 0.001 | 5.06× |
| Group by | 1,000 | 0.647 ± 0.013 | 0.117 ± 0.003 | 5.55× |
| Inner join | 1,000 | 0.305 ± 0.003 | 0.135 ± 0.002 | 2.26× |
| Sort with limit | 1,000 | 0.367 ± 0.007 | 0.091 ± 0.001 | 4.03× |
| Top 3 per team | 1,000 | 0.403 ± 0.005 | 0.060 ± 0.001 | 6.70× |
| Filtered aggregate | 1,000 | 0.202 ± 0.001 | 0.046 ± 0.001 | 4.37× |
| Date bucketing | 1,000 | 0.142 ± 0.000 | 0.027 ± 0.001 | 5.28× |
| JSON extraction | 1,000 | 0.231 ± 0.007 | 0.033 ± 0.001 | 7.04× |
| Bulk append | 1,000 | 0.150 ± 0.001 | 0.053 ± 0.001 | 2.84× |
| Small commits | 1,000 | 0.037 ± 0.001 | 0.029 ± 0.001 | 1.31× |
| Indexed update commit | 1,000 | 0.072 ± 0.001 | 0.035 ± 0.002 | 2.06× |
| Range delete commit | 1,000 | 0.039 ± 0.001 | 0.022 ± 0.001 | 1.81× |
| Update and delete rollback | 1,000 | 0.037 ± 0.001 | 0.029 ± 0.001 | 1.30× |
| Key hits and misses | 5,000 | 0.417 ± 0.003 | 0.260 ± 0.002 | 1.60× |
| Secondary index | 5,000 | 0.286 ± 0.006 | 0.081 ± 0.001 | 3.55× |
| Primary key ranges | 5,000 | 0.256 ± 0.009 | 0.111 ± 0.003 | 2.30× |
| Aggregate | 5,000 | 1.407 ± 0.012 | 0.093 ± 0.002 | 15.12× |
| Numeric filter | 5,000 | 1.359 ± 0.018 | 0.177 ± 0.005 | 7.69× |
| Text filter | 5,000 | 2.141 ± 0.032 | 0.295 ± 0.003 | 7.26× |
| Group by | 5,000 | 3.322 ± 0.033 | 0.332 ± 0.024 | 10.02× |
| Inner join | 5,000 | 0.328 ± 0.003 | 0.134 ± 0.001 | 2.45× |
| Sort with limit | 5,000 | 1.190 ± 0.015 | 0.161 ± 0.002 | 7.39× |
| Top 3 per team | 5,000 | 2.076 ± 0.021 | 0.116 ± 0.003 | 17.90× |
| Filtered aggregate | 5,000 | 0.988 ± 0.009 | 0.102 ± 0.005 | 9.65× |
| Date bucketing | 5,000 | 0.702 ± 0.010 | 0.061 ± 0.002 | 11.59× |
| JSON extraction | 5,000 | 1.179 ± 0.013 | 0.105 ± 0.004 | 11.18× |
| Bulk append | 5,000 | 0.190 ± 0.006 | 0.044 ± 0.002 | 4.31× |
| Small commits | 5,000 | 0.051 ± 0.003 | 0.029 ± 0.001 | 1.73× |
| Indexed update commit | 5,000 | 0.148 ± 0.004 | 0.048 ± 0.002 | 3.11× |
| Range delete commit | 5,000 | 0.073 ± 0.002 | 0.027 ± 0.001 | 2.74× |
| Update and delete rollback | 5,000 | 0.042 ± 0.002 | 0.028 ± 0.002 | 1.48× |
| Key hits and misses | 20,000 | 0.434 ± 0.004 | 0.279 ± 0.006 | 1.56× |
| Secondary index | 20,000 | 1.093 ± 0.011 | 0.239 ± 0.005 | 4.57× |
| Primary key ranges | 20,000 | 0.267 ± 0.005 | 0.116 ± 0.004 | 2.29× |
| Aggregate | 20,000 | 5.579 ± 0.135 | 0.341 ± 0.007 | 16.38× |
| Numeric filter | 20,000 | 5.461 ± 0.016 | 0.657 ± 0.008 | 8.31× |
| Text filter | 20,000 | 8.480 ± 0.112 | 1.194 ± 0.008 | 7.10× |
| Group by | 20,000 | 15.259 ± 0.095 | 1.141 ± 0.020 | 13.37× |
| Inner join | 20,000 | 0.331 ± 0.003 | 0.136 ± 0.003 | 2.44× |
| Sort with limit | 20,000 | 4.018 ± 0.048 | 0.395 ± 0.005 | 10.17× |
| Top 3 per team | 20,000 | 8.495 ± 0.041 | 0.388 ± 0.009 | 21.92× |
| Filtered aggregate | 20,000 | 4.498 ± 0.028 | 0.365 ± 0.025 | 12.31× |
| Date bucketing | 20,000 | 2.897 ± 0.014 | 0.217 ± 0.002 | 13.33× |
| JSON extraction | 20,000 | 4.744 ± 0.018 | 0.404 ± 0.003 | 11.75× |
| Bulk append | 20,000 | 0.296 ± 0.006 | 0.051 ± 0.002 | 5.85× |
| Small commits | 20,000 | 0.063 ± 0.001 | 0.034 ± 0.003 | 1.83× |
| Indexed update commit | 20,000 | 0.172 ± 0.003 | 0.067 ± 0.004 | 2.56× |
| Range delete commit | 20,000 | 0.107 ± 0.003 | 0.046 ± 0.002 | 2.34× |
| Update and delete rollback | 20,000 | 0.055 ± 0.002 | 0.036 ± 0.002 | 1.52× |
| Key hits and misses | 100,000 | 0.442 ± 0.007 | 0.318 ± 0.006 | 1.39× |
| Secondary index | 100,000 | 5.761 ± 0.042 | 2.217 ± 0.072 | 2.60× |
| Primary key ranges | 100,000 | 0.255 ± 0.006 | 0.146 ± 0.006 | 1.74× |
| Aggregate | 100,000 | 27.823 ± 0.173 | 4.332 ± 0.106 | 6.42× |
| Numeric filter | 100,000 | 27.697 ± 0.150 | 5.641 ± 0.055 | 4.91× |
| Text filter | 100,000 | 43.676 ± 0.390 | 11.101 ± 0.080 | 3.93× |
| Group by | 100,000 | 101.844 ± 0.278 | 10.078 ± 0.109 | 10.11× |
| Inner join | 100,000 | 0.319 ± 0.008 | 0.158 ± 0.006 | 2.02× |
| Sort with limit | 100,000 | 18.932 ± 0.506 | 2.944 ± 0.026 | 6.43× |
| Top 3 per team | 100,000 | 50.224 ± 0.243 | 2.873 ± 0.065 | 17.48× |
| Filtered aggregate | 100,000 | 28.255 ± 0.127 | 3.369 ± 0.113 | 8.39× |
| Date bucketing | 100,000 | 17.973 ± 0.134 | 1.958 ± 0.041 | 9.18× |
| JSON extraction | 100,000 | 23.836 ± 0.219 | 2.446 ± 0.071 | 9.74× |
| Bulk append | 100,000 | 0.682 ± 0.013 | 0.351 ± 0.012 | 1.94× |
| Small commits | 100,000 | 0.064 ± 0.003 | 0.046 ± 0.001 | 1.38× |
| Indexed update commit | 100,000 | 0.220 ± 0.001 | 0.105 ± 0.003 | 2.09× |
| Range delete commit | 100,000 | 0.150 ± 0.007 | 0.122 ± 0.005 | 1.22× |
| Update and delete rollback | 100,000 | 0.061 ± 0.002 | 0.051 ± 0.001 | 1.19× |
