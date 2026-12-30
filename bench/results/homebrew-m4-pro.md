# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `d6acbda205e1` with a clean working tree.

## CLI wall time

SQLite CLI 3.53.4 (`7cb4106f0c7f`) and Blood SQLite (`4eb6c418d800`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.468 ± 0.043 | 2.053 ± 0.056 | 1.20× |
| Memory bulk insert | 1,000 | 3.119 ± 0.025 | 2.288 ± 0.040 | 1.36× |
| File bulk create | 1,000 | 3.613 ± 0.126 | 10.143 ± 0.524 | 0.36× |
| File bulk append | 1,000 | 3.725 ± 0.294 | 11.033 ± 0.478 | 0.34× |
| File small commits | 1,000 | 4.350 ± 0.128 | 33.401 ± 0.864 | 0.13× |
| File indexed update commit | 1,000 | 3.188 ± 0.068 | 10.320 ± 0.264 | 0.31× |
| File range delete commit | 1,000 | 3.142 ± 0.093 | 10.411 ± 0.341 | 0.30× |
| File update and delete rollback | 1,000 | 2.969 ± 0.050 | 2.312 ± 0.021 | 1.28× |
| File key hits and misses | 1,000 | 4.639 ± 0.086 | 2.788 ± 0.036 | 1.66× |
| File secondary index | 1,000 | 3.048 ± 0.066 | 2.369 ± 0.037 | 1.29× |
| File primary key ranges | 1,000 | 3.340 ± 0.031 | 2.447 ± 0.058 | 1.37× |
| File aggregate | 1,000 | 3.185 ± 0.106 | 2.427 ± 0.135 | 1.31× |
| File numeric filter | 1,000 | 3.133 ± 0.083 | 2.355 ± 0.039 | 1.33× |
| File text filter | 1,000 | 3.241 ± 0.041 | 2.342 ± 0.060 | 1.38× |
| File group by | 1,000 | 3.454 ± 0.016 | 2.417 ± 0.072 | 1.43× |
| File inner join | 1,000 | 3.493 ± 0.053 | 2.538 ± 0.023 | 1.38× |
| File sort with limit | 1,000 | 3.178 ± 0.030 | 2.344 ± 0.045 | 1.36× |
| File top 3 per team | 1,000 | 3.193 ± 0.055 | 2.373 ± 0.061 | 1.35× |
| File filtered aggregate | 1,000 | 2.966 ± 0.005 | 2.321 ± 0.062 | 1.28× |
| File date bucketing | 1,000 | 3.010 ± 0.086 | 2.300 ± 0.032 | 1.31× |
| File json extraction | 1,000 | 2.985 ± 0.088 | 2.303 ± 0.034 | 1.30× |
| File reopen and key hit | 1,000 | 2.791 ± 0.060 | 2.279 ± 0.054 | 1.22× |
| Memory bulk insert | 5,000 | 5.432 ± 0.015 | 3.535 ± 0.064 | 1.54× |
| File bulk create | 5,000 | 5.853 ± 0.076 | 11.847 ± 0.553 | 0.49× |
| File bulk append | 5,000 | 3.601 ± 0.032 | 9.809 ± 0.488 | 0.37× |
| File small commits | 5,000 | 4.362 ± 0.301 | 32.810 ± 1.802 | 0.13× |
| File indexed update commit | 5,000 | 3.442 ± 0.074 | 10.221 ± 0.596 | 0.34× |
| File range delete commit | 5,000 | 3.337 ± 0.073 | 10.260 ± 0.395 | 0.33× |
| File update and delete rollback | 5,000 | 3.064 ± 0.062 | 2.547 ± 0.035 | 1.20× |
| File key hits and misses | 5,000 | 4.715 ± 0.061 | 2.756 ± 0.042 | 1.71× |
| File secondary index | 5,000 | 3.345 ± 0.040 | 2.545 ± 0.038 | 1.31× |
| File primary key ranges | 5,000 | 3.360 ± 0.029 | 2.538 ± 0.018 | 1.32× |
| File aggregate | 5,000 | 4.119 ± 0.042 | 2.430 ± 0.025 | 1.69× |
| File numeric filter | 5,000 | 4.102 ± 0.030 | 2.628 ± 0.054 | 1.56× |
| File text filter | 5,000 | 4.905 ± 0.074 | 2.799 ± 0.035 | 1.75× |
| File group by | 5,000 | 6.149 ± 0.054 | 2.661 ± 0.043 | 2.31× |
| File inner join | 5,000 | 3.462 ± 0.052 | 2.518 ± 0.048 | 1.37× |
| File sort with limit | 5,000 | 4.193 ± 0.187 | 2.719 ± 0.104 | 1.54× |
| File top 3 per team | 5,000 | 4.771 ± 0.050 | 2.572 ± 0.085 | 1.85× |
| File filtered aggregate | 5,000 | 3.822 ± 0.066 | 2.590 ± 0.082 | 1.48× |
| File date bucketing | 5,000 | 3.568 ± 0.045 | 2.517 ± 0.080 | 1.42× |
| File json extraction | 5,000 | 3.834 ± 0.044 | 2.487 ± 0.040 | 1.54× |
| File reopen and key hit | 5,000 | 2.725 ± 0.047 | 2.215 ± 0.054 | 1.23× |
| Memory bulk insert | 20,000 | 14.483 ± 0.101 | 7.807 ± 0.130 | 1.86× |
| File bulk create | 20,000 | 15.597 ± 0.985 | 17.338 ± 1.138 | 0.90× |
| File bulk append | 20,000 | 5.153 ± 0.283 | 12.036 ± 0.610 | 0.43× |
| File small commits | 20,000 | 4.945 ± 0.520 | 33.861 ± 1.757 | 0.15× |
| File indexed update commit | 20,000 | 3.745 ± 0.074 | 11.016 ± 0.545 | 0.34× |
| File range delete commit | 20,000 | 3.721 ± 0.076 | 11.417 ± 0.750 | 0.33× |
| File update and delete rollback | 20,000 | 3.446 ± 0.047 | 3.223 ± 0.052 | 1.07× |
| File key hits and misses | 20,000 | 4.975 ± 0.078 | 2.865 ± 0.043 | 1.74× |
| File secondary index | 20,000 | 4.633 ± 0.021 | 3.562 ± 0.043 | 1.30× |
| File primary key ranges | 20,000 | 3.564 ± 0.008 | 2.713 ± 0.068 | 1.31× |
| File aggregate | 20,000 | 8.696 ± 0.123 | 3.277 ± 0.059 | 2.65× |
| File numeric filter | 20,000 | 8.706 ± 0.259 | 3.945 ± 0.051 | 2.21× |
| File text filter | 20,000 | 11.150 ± 0.078 | 4.364 ± 0.064 | 2.55× |
| File group by | 20,000 | 18.042 ± 0.166 | 3.802 ± 0.080 | 4.75× |
| File inner join | 20,000 | 3.542 ± 0.037 | 2.648 ± 0.036 | 1.34× |
| File sort with limit | 20,000 | 6.906 ± 0.082 | 3.458 ± 0.070 | 2.00× |
| File top 3 per team | 20,000 | 11.189 ± 0.067 | 3.197 ± 0.059 | 3.50× |
| File filtered aggregate | 20,000 | 7.268 ± 0.111 | 3.233 ± 0.073 | 2.25× |
| File date bucketing | 20,000 | 5.855 ± 0.096 | 3.103 ± 0.098 | 1.89× |
| File json extraction | 20,000 | 7.607 ± 0.087 | 3.671 ± 0.181 | 2.07× |
| File reopen and key hit | 20,000 | 2.829 ± 0.054 | 2.324 ± 0.051 | 1.22× |
| Memory bulk insert | 100,000 | 67.243 ± 0.235 | 31.547 ± 0.406 | 2.13× |
| File bulk create | 100,000 | 67.903 ± 0.598 | 44.642 ± 0.707 | 1.52× |
| File bulk append | 100,000 | 7.487 ± 0.232 | 17.192 ± 0.502 | 0.44× |
| File small commits | 100,000 | 5.164 ± 0.147 | 45.361 ± 0.742 | 0.11× |
| File indexed update commit | 100,000 | 5.190 ± 0.120 | 20.149 ± 0.359 | 0.26× |
| File range delete commit | 100,000 | 5.183 ± 0.212 | 20.377 ± 0.338 | 0.25× |
| File update and delete rollback | 100,000 | 4.230 ± 0.049 | 6.902 ± 0.199 | 0.61× |
| File key hits and misses | 100,000 | 5.202 ± 0.048 | 3.163 ± 0.044 | 1.64× |
| File secondary index | 100,000 | 18.619 ± 0.250 | 9.043 ± 0.166 | 2.06× |
| File primary key ranges | 100,000 | 3.703 ± 0.045 | 2.934 ± 0.037 | 1.26× |
| File aggregate | 100,000 | 33.237 ± 0.398 | 6.905 ± 0.141 | 4.81× |
| File numeric filter | 100,000 | 33.736 ± 0.204 | 10.249 ± 0.100 | 3.29× |
| File text filter | 100,000 | 47.638 ± 0.408 | 13.015 ± 0.153 | 3.66× |
| File group by | 100,000 | 106.867 ± 0.817 | 10.505 ± 0.205 | 10.17× |
| File inner join | 100,000 | 3.753 ± 0.066 | 2.838 ± 0.072 | 1.32× |
| File sort with limit | 100,000 | 24.552 ± 0.222 | 8.029 ± 0.138 | 3.06× |
| File top 3 per team | 100,000 | 53.379 ± 0.460 | 7.584 ± 0.293 | 7.04× |
| File filtered aggregate | 100,000 | 32.394 ± 0.317 | 7.420 ± 0.175 | 4.37× |
| File date bucketing | 100,000 | 21.847 ± 0.080 | 6.749 ± 0.066 | 3.24× |
| File json extraction | 100,000 | 27.338 ± 0.535 | 9.057 ± 0.156 | 3.02× |
| File reopen and key hit | 100,000 | 3.083 ± 0.019 | 2.532 ± 0.064 | 1.22× |

## Steady-state SQL time

SQLite library 3.53.4 (`2ecda4b1df06`) and Blood SQLite (`4eb6c418d800`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.383 ± 0.003 | 0.286 ± 0.001 | 1.34× |
| Secondary index | 1,000 | 0.086 ± 0.001 | 0.049 ± 0.001 | 1.76× |
| Primary key ranges | 1,000 | 0.236 ± 0.003 | 0.113 ± 0.001 | 2.10× |
| Aggregate | 1,000 | 0.274 ± 0.005 | 0.036 ± 0.001 | 7.55× |
| Numeric filter | 1,000 | 0.274 ± 0.004 | 0.060 ± 0.002 | 4.53× |
| Text filter | 1,000 | 0.431 ± 0.002 | 0.086 ± 0.003 | 5.03× |
| Group by | 1,000 | 0.639 ± 0.006 | 0.118 ± 0.003 | 5.42× |
| Inner join | 1,000 | 0.301 ± 0.003 | 0.135 ± 0.001 | 2.23× |
| Sort with limit | 1,000 | 0.367 ± 0.005 | 0.092 ± 0.002 | 4.00× |
| Top 3 per team | 1,000 | 0.402 ± 0.004 | 0.057 ± 0.002 | 7.01× |
| Filtered aggregate | 1,000 | 0.201 ± 0.002 | 0.046 ± 0.002 | 4.40× |
| Date bucketing | 1,000 | 0.143 ± 0.001 | 0.028 ± 0.002 | 5.19× |
| JSON extraction | 1,000 | 0.232 ± 0.005 | 0.032 ± 0.002 | 7.21× |
| Bulk append | 1,000 | 0.150 ± 0.001 | 0.053 ± 0.002 | 2.82× |
| Small commits | 1,000 | 0.037 ± 0.000 | 0.028 ± 0.002 | 1.33× |
| Indexed update commit | 1,000 | 0.072 ± 0.001 | 0.032 ± 0.001 | 2.28× |
| Range delete commit | 1,000 | 0.039 ± 0.000 | 0.021 ± 0.001 | 1.84× |
| Update and delete rollback | 1,000 | 0.037 ± 0.000 | 0.028 ± 0.001 | 1.35× |
| Key hits and misses | 5,000 | 0.413 ± 0.007 | 0.282 ± 0.002 | 1.46× |
| Secondary index | 5,000 | 0.283 ± 0.011 | 0.081 ± 0.001 | 3.49× |
| Primary key ranges | 5,000 | 0.242 ± 0.005 | 0.113 ± 0.002 | 2.15× |
| Aggregate | 5,000 | 1.377 ± 0.043 | 0.090 ± 0.002 | 15.34× |
| Numeric filter | 5,000 | 1.351 ± 0.011 | 0.174 ± 0.004 | 7.78× |
| Text filter | 5,000 | 2.102 ± 0.021 | 0.293 ± 0.002 | 7.16× |
| Group by | 5,000 | 3.291 ± 0.030 | 0.313 ± 0.006 | 10.53× |
| Inner join | 5,000 | 0.328 ± 0.012 | 0.138 ± 0.003 | 2.38× |
| Sort with limit | 5,000 | 1.181 ± 0.026 | 0.160 ± 0.004 | 7.37× |
| Top 3 per team | 5,000 | 2.051 ± 0.025 | 0.115 ± 0.002 | 17.91× |
| Filtered aggregate | 5,000 | 0.974 ± 0.011 | 0.098 ± 0.002 | 9.91× |
| Date bucketing | 5,000 | 0.698 ± 0.011 | 0.067 ± 0.004 | 10.47× |
| JSON extraction | 5,000 | 1.155 ± 0.021 | 0.105 ± 0.003 | 10.97× |
| Bulk append | 5,000 | 0.189 ± 0.006 | 0.047 ± 0.002 | 3.99× |
| Small commits | 5,000 | 0.048 ± 0.002 | 0.029 ± 0.003 | 1.61× |
| Indexed update commit | 5,000 | 0.147 ± 0.005 | 0.050 ± 0.003 | 2.96× |
| Range delete commit | 5,000 | 0.072 ± 0.001 | 0.027 ± 0.001 | 2.70× |
| Update and delete rollback | 5,000 | 0.041 ± 0.001 | 0.029 ± 0.002 | 1.41× |
| Key hits and misses | 20,000 | 0.428 ± 0.004 | 0.294 ± 0.006 | 1.46× |
| Secondary index | 20,000 | 1.083 ± 0.009 | 0.241 ± 0.004 | 4.50× |
| Primary key ranges | 20,000 | 0.260 ± 0.005 | 0.115 ± 0.002 | 2.26× |
| Aggregate | 20,000 | 5.502 ± 0.120 | 0.337 ± 0.009 | 16.32× |
| Numeric filter | 20,000 | 5.416 ± 0.041 | 0.648 ± 0.008 | 8.36× |
| Text filter | 20,000 | 8.520 ± 0.069 | 1.169 ± 0.011 | 7.29× |
| Group by | 20,000 | 15.064 ± 0.041 | 1.112 ± 0.018 | 13.54× |
| Inner join | 20,000 | 0.330 ± 0.005 | 0.135 ± 0.003 | 2.44× |
| Sort with limit | 20,000 | 3.958 ± 0.080 | 0.376 ± 0.006 | 10.54× |
| Top 3 per team | 20,000 | 8.527 ± 0.039 | 0.361 ± 0.016 | 23.59× |
| Filtered aggregate | 20,000 | 4.418 ± 0.021 | 0.336 ± 0.005 | 13.17× |
| Date bucketing | 20,000 | 2.858 ± 0.020 | 0.218 ± 0.007 | 13.11× |
| JSON extraction | 20,000 | 4.706 ± 0.042 | 0.398 ± 0.004 | 11.82× |
| Bulk append | 20,000 | 0.292 ± 0.004 | 0.051 ± 0.002 | 5.78× |
| Small commits | 20,000 | 0.060 ± 0.003 | 0.032 ± 0.003 | 1.87× |
| Indexed update commit | 20,000 | 0.179 ± 0.007 | 0.067 ± 0.001 | 2.69× |
| Range delete commit | 20,000 | 0.104 ± 0.004 | 0.047 ± 0.002 | 2.20× |
| Update and delete rollback | 20,000 | 0.054 ± 0.001 | 0.037 ± 0.004 | 1.47× |
| Key hits and misses | 100,000 | 0.425 ± 0.009 | 0.340 ± 0.005 | 1.25× |
| Secondary index | 100,000 | 5.683 ± 0.049 | 2.299 ± 0.125 | 2.47× |
| Primary key ranges | 100,000 | 0.257 ± 0.006 | 0.140 ± 0.008 | 1.83× |
| Aggregate | 100,000 | 28.062 ± 0.498 | 4.300 ± 0.090 | 6.53× |
| Numeric filter | 100,000 | 27.643 ± 0.179 | 5.673 ± 0.104 | 4.87× |
| Text filter | 100,000 | 43.386 ± 0.560 | 11.003 ± 0.195 | 3.94× |
| Group by | 100,000 | 100.826 ± 0.805 | 10.408 ± 0.408 | 9.69× |
| Inner join | 100,000 | 0.315 ± 0.007 | 0.151 ± 0.005 | 2.09× |
| Sort with limit | 100,000 | 18.878 ± 0.470 | 2.994 ± 0.075 | 6.31× |
| Top 3 per team | 100,000 | 50.492 ± 0.518 | 2.967 ± 0.172 | 17.02× |
| Filtered aggregate | 100,000 | 28.177 ± 0.259 | 3.373 ± 0.081 | 8.35× |
| Date bucketing | 100,000 | 17.596 ± 0.270 | 1.791 ± 0.040 | 9.82× |
| JSON extraction | 100,000 | 23.384 ± 0.172 | 2.410 ± 0.088 | 9.70× |
| Bulk append | 100,000 | 0.698 ± 0.011 | 0.383 ± 0.017 | 1.82× |
| Small commits | 100,000 | 0.059 ± 0.002 | 0.048 ± 0.002 | 1.23× |
| Indexed update commit | 100,000 | 0.224 ± 0.004 | 0.099 ± 0.005 | 2.26× |
| Range delete commit | 100,000 | 0.146 ± 0.004 | 0.137 ± 0.009 | 1.07× |
| Update and delete rollback | 100,000 | 0.060 ± 0.003 | 0.051 ± 0.003 | 1.18× |
