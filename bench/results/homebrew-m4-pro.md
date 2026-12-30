# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fb1f45d9a2fd` with a clean working tree.

## CLI wall time

SQLite CLI 3.53.4 (`7cb4106f0c7f`) and Blood SQLite (`69ae6aa057bf`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.406 ± 0.034 | 1.949 ± 0.020 | 1.23× |
| Memory bulk insert | 1,000 | 4.393 ± 0.497 | 3.639 ± 0.367 | 1.21× |
| File bulk create | 1,000 | 4.272 ± 0.378 | 11.284 ± 0.306 | 0.38× |
| File bulk append | 1,000 | 3.908 ± 0.191 | 11.190 ± 0.498 | 0.35× |
| File small commits | 1,000 | 4.558 ± 0.242 | 33.079 ± 1.042 | 0.14× |
| File indexed update commit | 1,000 | 3.257 ± 0.077 | 10.244 ± 0.287 | 0.32× |
| File range delete commit | 1,000 | 3.287 ± 0.188 | 10.392 ± 0.593 | 0.32× |
| File update and delete rollback | 1,000 | 2.938 ± 0.023 | 2.460 ± 0.131 | 1.19× |
| File key hits and misses | 1,000 | 4.532 ± 0.044 | 2.703 ± 0.047 | 1.68× |
| File secondary index | 1,000 | 2.940 ± 0.040 | 2.284 ± 0.023 | 1.29× |
| File primary key ranges | 1,000 | 3.307 ± 0.056 | 2.434 ± 0.020 | 1.36× |
| File aggregate | 1,000 | 2.998 ± 0.041 | 2.610 ± 0.047 | 1.15× |
| File numeric filter | 1,000 | 3.266 ± 0.193 | 2.824 ± 0.049 | 1.16× |
| File text filter | 1,000 | 3.294 ± 0.077 | 3.146 ± 0.042 | 1.05× |
| File group by | 1,000 | 3.428 ± 0.034 | 2.701 ± 0.106 | 1.27× |
| File inner join | 1,000 | 3.447 ± 0.052 | 2.599 ± 0.033 | 1.33× |
| File sort with limit | 1,000 | 3.176 ± 0.055 | 2.598 ± 0.084 | 1.22× |
| File top 3 per team | 1,000 | 3.114 ± 0.014 | 2.690 ± 0.060 | 1.16× |
| File filtered aggregate | 1,000 | 2.911 ± 0.056 | 2.453 ± 0.070 | 1.19× |
| File date bucketing | 1,000 | 2.819 ± 0.035 | 2.504 ± 0.022 | 1.13× |
| File json extraction | 1,000 | 2.973 ± 0.076 | 2.697 ± 0.049 | 1.10× |
| File reopen and key hit | 1,000 | 2.731 ± 0.108 | 2.103 ± 0.030 | 1.30× |
| Memory bulk insert | 5,000 | 5.440 ± 0.043 | 5.531 ± 0.021 | 0.98× |
| File bulk create | 5,000 | 5.890 ± 0.085 | 13.822 ± 0.255 | 0.43× |
| File bulk append | 5,000 | 3.517 ± 0.044 | 11.387 ± 0.123 | 0.31× |
| File small commits | 5,000 | 4.496 ± 0.350 | 33.934 ± 0.506 | 0.13× |
| File indexed update commit | 5,000 | 3.302 ± 0.041 | 10.848 ± 0.683 | 0.30× |
| File range delete commit | 5,000 | 3.337 ± 0.076 | 11.292 ± 0.700 | 0.30× |
| File update and delete rollback | 5,000 | 3.056 ± 0.078 | 3.038 ± 0.029 | 1.01× |
| File key hits and misses | 5,000 | 4.616 ± 0.032 | 2.787 ± 0.103 | 1.66× |
| File secondary index | 5,000 | 3.313 ± 0.043 | 2.691 ± 0.050 | 1.23× |
| File primary key ranges | 5,000 | 3.465 ± 0.083 | 2.781 ± 0.085 | 1.25× |
| File aggregate | 5,000 | 4.264 ± 0.065 | 4.476 ± 0.043 | 0.95× |
| File numeric filter | 5,000 | 4.176 ± 0.048 | 5.282 ± 0.080 | 0.79× |
| File text filter | 5,000 | 4.985 ± 0.132 | 6.657 ± 0.071 | 0.75× |
| File group by | 5,000 | 6.169 ± 0.066 | 4.662 ± 0.100 | 1.32× |
| File inner join | 5,000 | 3.461 ± 0.020 | 2.725 ± 0.015 | 1.27× |
| File sort with limit | 5,000 | 4.013 ± 0.051 | 3.550 ± 0.031 | 1.13× |
| File top 3 per team | 5,000 | 4.797 ± 0.043 | 5.020 ± 0.057 | 0.96× |
| File filtered aggregate | 5,000 | 3.802 ± 0.055 | 3.379 ± 0.058 | 1.13× |
| File date bucketing | 5,000 | 3.474 ± 0.049 | 3.733 ± 0.043 | 0.93× |
| File json extraction | 5,000 | 3.850 ± 0.065 | 4.573 ± 0.081 | 0.84× |
| File reopen and key hit | 5,000 | 2.642 ± 0.056 | 2.123 ± 0.044 | 1.24× |
| Memory bulk insert | 20,000 | 14.770 ± 0.301 | 16.754 ± 0.414 | 0.88× |
| File bulk create | 20,000 | 14.931 ± 0.162 | 24.860 ± 0.363 | 0.60× |
| File bulk append | 20,000 | 4.216 ± 0.114 | 14.595 ± 0.478 | 0.29× |
| File small commits | 20,000 | 4.506 ± 0.333 | 39.392 ± 0.770 | 0.11× |
| File indexed update commit | 20,000 | 3.852 ± 0.203 | 14.944 ± 0.527 | 0.26× |
| File range delete commit | 20,000 | 3.970 ± 0.347 | 14.944 ± 0.206 | 0.27× |
| File update and delete rollback | 20,000 | 3.877 ± 0.254 | 5.700 ± 0.202 | 0.68× |
| File key hits and misses | 20,000 | 4.825 ± 0.074 | 2.990 ± 0.110 | 1.61× |
| File secondary index | 20,000 | 4.729 ± 0.023 | 4.263 ± 0.085 | 1.11× |
| File primary key ranges | 20,000 | 3.642 ± 0.138 | 2.993 ± 0.061 | 1.22× |
| File aggregate | 20,000 | 8.905 ± 0.266 | 11.499 ± 0.109 | 0.77× |
| File numeric filter | 20,000 | 8.599 ± 0.131 | 14.478 ± 0.197 | 0.59× |
| File text filter | 20,000 | 11.231 ± 0.188 | 20.560 ± 0.199 | 0.55× |
| File group by | 20,000 | 18.300 ± 0.185 | 11.689 ± 0.108 | 1.57× |
| File inner join | 20,000 | 3.470 ± 0.029 | 2.854 ± 0.080 | 1.22× |
| File sort with limit | 20,000 | 6.893 ± 0.112 | 7.192 ± 0.096 | 0.96× |
| File top 3 per team | 20,000 | 11.957 ± 0.287 | 15.750 ± 0.286 | 0.76× |
| File filtered aggregate | 20,000 | 7.555 ± 0.182 | 7.346 ± 0.082 | 1.03× |
| File date bucketing | 20,000 | 5.966 ± 0.113 | 8.785 ± 0.035 | 0.68× |
| File json extraction | 20,000 | 7.966 ± 0.284 | 12.474 ± 0.300 | 0.64× |
| File reopen and key hit | 20,000 | 2.940 ± 0.069 | 2.392 ± 0.053 | 1.23× |
| Memory bulk insert | 100,000 | 67.693 ± 0.357 | 80.510 ± 0.159 | 0.84× |
| File bulk create | 100,000 | 68.375 ± 0.463 | 92.622 ± 0.556 | 0.74× |
| File bulk append | 100,000 | 7.554 ± 0.184 | 39.154 ± 0.665 | 0.19× |
| File small commits | 100,000 | 5.228 ± 0.238 | 79.633 ± 1.099 | 0.07× |
| File indexed update commit | 100,000 | 5.310 ± 0.100 | 36.866 ± 0.776 | 0.14× |
| File range delete commit | 100,000 | 5.175 ± 0.202 | 37.605 ± 1.144 | 0.14× |
| File update and delete rollback | 100,000 | 4.267 ± 0.163 | 23.049 ± 0.494 | 0.19× |
| File key hits and misses | 100,000 | 5.278 ± 0.068 | 3.467 ± 0.097 | 1.52× |
| File secondary index | 100,000 | 19.400 ± 0.438 | 13.362 ± 0.351 | 1.45× |
| File primary key ranges | 100,000 | 4.963 ± 0.331 | 4.385 ± 0.491 | 1.13× |
| File aggregate | 100,000 | 34.959 ± 0.232 | 63.272 ± 1.200 | 0.55× |
| File numeric filter | 100,000 | 34.308 ± 0.327 | 69.756 ± 0.484 | 0.49× |
| File text filter | 100,000 | 48.137 ± 0.779 | 111.989 ± 1.199 | 0.43× |
| File group by | 100,000 | 108.339 ± 1.282 | 58.646 ± 0.800 | 1.85× |
| File inner join | 100,000 | 3.899 ± 0.042 | 3.268 ± 0.073 | 1.19× |
| File sort with limit | 100,000 | 24.538 ± 0.492 | 31.892 ± 0.251 | 0.77× |
| File top 3 per team | 100,000 | 53.836 ± 0.407 | 104.296 ± 1.231 | 0.52× |
| File filtered aggregate | 100,000 | 32.960 ± 0.245 | 35.130 ± 0.205 | 0.94× |
| File date bucketing | 100,000 | 22.329 ± 0.184 | 40.890 ± 0.125 | 0.55× |
| File json extraction | 100,000 | 27.715 ± 0.331 | 58.824 ± 0.398 | 0.47× |
| File reopen and key hit | 100,000 | 3.123 ± 0.107 | 2.857 ± 0.067 | 1.09× |

## Steady-state SQL time

SQLite library 3.53.4 (`2ecda4b1df06`) and Blood SQLite (`69ae6aa057bf`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.387 ± 0.004 | 0.302 ± 0.004 | 1.28× |
| Secondary index | 1,000 | 0.086 ± 0.001 | 0.057 ± 0.001 | 1.50× |
| Primary key ranges | 1,000 | 0.237 ± 0.001 | 0.218 ± 0.003 | 1.09× |
| Aggregate | 1,000 | 0.282 ± 0.007 | 0.308 ± 0.006 | 0.92× |
| Numeric filter | 1,000 | 0.275 ± 0.002 | 0.441 ± 0.003 | 0.62× |
| Text filter | 1,000 | 0.428 ± 0.011 | 0.748 ± 0.015 | 0.57× |
| Group by | 1,000 | 0.646 ± 0.012 | 0.363 ± 0.005 | 1.78× |
| Inner join | 1,000 | 0.304 ± 0.003 | 0.343 ± 0.003 | 0.89× |
| Sort with limit | 1,000 | 0.365 ± 0.007 | 0.286 ± 0.004 | 1.28× |
| Top 3 per team | 1,000 | 0.404 ± 0.003 | 0.375 ± 0.003 | 1.07× |
| Filtered aggregate | 1,000 | 0.203 ± 0.002 | 0.123 ± 0.002 | 1.64× |
| Date bucketing | 1,000 | 0.143 ± 0.001 | 0.179 ± 0.003 | 0.80× |
| JSON extraction | 1,000 | 0.228 ± 0.002 | 0.334 ± 0.006 | 0.68× |
| Bulk append | 1,000 | 0.150 ± 0.001 | 0.141 ± 0.002 | 1.07× |
| Small commits | 1,000 | 0.038 ± 0.000 | 0.030 ± 0.001 | 1.25× |
| Indexed update commit | 1,000 | 0.072 ± 0.001 | 0.040 ± 0.002 | 1.78× |
| Range delete commit | 1,000 | 0.038 ± 0.001 | 0.028 ± 0.001 | 1.35× |
| Update and delete rollback | 1,000 | 0.038 ± 0.001 | 0.042 ± 0.001 | 0.90× |
| Key hits and misses | 5,000 | 0.412 ± 0.008 | 0.323 ± 0.007 | 1.28× |
| Secondary index | 5,000 | 0.287 ± 0.009 | 0.168 ± 0.002 | 1.71× |
| Primary key ranges | 5,000 | 0.259 ± 0.009 | 0.233 ± 0.008 | 1.11× |
| Aggregate | 5,000 | 1.393 ± 0.029 | 1.558 ± 0.011 | 0.89× |
| Numeric filter | 5,000 | 1.354 ± 0.022 | 2.244 ± 0.020 | 0.60× |
| Text filter | 5,000 | 2.122 ± 0.029 | 3.792 ± 0.024 | 0.56× |
| Group by | 5,000 | 3.325 ± 0.038 | 1.680 ± 0.027 | 1.98× |
| Inner join | 5,000 | 0.317 ± 0.005 | 0.359 ± 0.004 | 0.88× |
| Sort with limit | 5,000 | 1.206 ± 0.011 | 0.734 ± 0.025 | 1.64× |
| Top 3 per team | 5,000 | 2.062 ± 0.028 | 2.048 ± 0.022 | 1.01× |
| Filtered aggregate | 5,000 | 0.983 ± 0.005 | 0.526 ± 0.008 | 1.87× |
| Date bucketing | 5,000 | 0.702 ± 0.004 | 0.889 ± 0.014 | 0.79× |
| JSON extraction | 5,000 | 1.170 ± 0.011 | 1.711 ± 0.011 | 0.68× |
| Bulk append | 5,000 | 0.186 ± 0.005 | 0.177 ± 0.003 | 1.05× |
| Small commits | 5,000 | 0.048 ± 0.001 | 0.066 ± 0.002 | 0.72× |
| Indexed update commit | 5,000 | 0.145 ± 0.004 | 0.081 ± 0.004 | 1.79× |
| Range delete commit | 5,000 | 0.080 ± 0.001 | 0.062 ± 0.002 | 1.29× |
| Update and delete rollback | 5,000 | 0.044 ± 0.002 | 0.079 ± 0.003 | 0.56× |
| Key hits and misses | 20,000 | 0.428 ± 0.008 | 0.350 ± 0.005 | 1.23× |
| Secondary index | 20,000 | 1.091 ± 0.012 | 0.698 ± 0.005 | 1.56× |
| Primary key ranges | 20,000 | 0.261 ± 0.006 | 0.239 ± 0.005 | 1.09× |
| Aggregate | 20,000 | 5.554 ± 0.105 | 6.337 ± 0.044 | 0.88× |
| Numeric filter | 20,000 | 5.434 ± 0.024 | 9.123 ± 0.036 | 0.60× |
| Text filter | 20,000 | 8.422 ± 0.044 | 15.318 ± 0.156 | 0.55× |
| Group by | 20,000 | 15.197 ± 0.054 | 6.683 ± 0.052 | 2.27× |
| Inner join | 20,000 | 0.330 ± 0.005 | 0.370 ± 0.005 | 0.89× |
| Sort with limit | 20,000 | 4.033 ± 0.067 | 2.157 ± 0.077 | 1.87× |
| Top 3 per team | 20,000 | 8.498 ± 0.052 | 9.504 ± 0.088 | 0.89× |
| Filtered aggregate | 20,000 | 4.423 ± 0.007 | 2.173 ± 0.023 | 2.04× |
| Date bucketing | 20,000 | 2.885 ± 0.028 | 3.594 ± 0.051 | 0.80× |
| JSON extraction | 20,000 | 4.713 ± 0.020 | 6.948 ± 0.041 | 0.68× |
| Bulk append | 20,000 | 0.294 ± 0.004 | 0.313 ± 0.004 | 0.94× |
| Small commits | 20,000 | 0.062 ± 0.002 | 0.204 ± 0.008 | 0.31× |
| Indexed update commit | 20,000 | 0.181 ± 0.004 | 0.148 ± 0.005 | 1.22× |
| Range delete commit | 20,000 | 0.107 ± 0.002 | 0.182 ± 0.002 | 0.59× |
| Update and delete rollback | 20,000 | 0.054 ± 0.001 | 0.254 ± 0.003 | 0.21× |
| Key hits and misses | 100,000 | 0.424 ± 0.008 | 0.466 ± 0.003 | 0.91× |
| Secondary index | 100,000 | 5.644 ± 0.122 | 7.479 ± 0.352 | 0.75× |
| Primary key ranges | 100,000 | 0.252 ± 0.009 | 0.284 ± 0.009 | 0.89× |
| Aggregate | 100,000 | 28.386 ± 0.771 | 40.343 ± 0.623 | 0.70× |
| Numeric filter | 100,000 | 27.951 ± 0.225 | 47.737 ± 0.554 | 0.59× |
| Text filter | 100,000 | 43.635 ± 0.586 | 94.004 ± 2.395 | 0.46× |
| Group by | 100,000 | 102.479 ± 2.158 | 36.814 ± 0.851 | 2.78× |
| Inner join | 100,000 | 0.325 ± 0.007 | 0.404 ± 0.007 | 0.80× |
| Sort with limit | 100,000 | 19.003 ± 0.660 | 12.594 ± 1.204 | 1.51× |
| Top 3 per team | 100,000 | 50.271 ± 0.184 | 81.404 ± 0.632 | 0.62× |
| Filtered aggregate | 100,000 | 28.397 ± 0.282 | 11.566 ± 0.188 | 2.46× |
| Date bucketing | 100,000 | 17.941 ± 0.118 | 18.529 ± 0.321 | 0.97× |
| JSON extraction | 100,000 | 23.860 ± 0.147 | 35.371 ± 0.227 | 0.67× |
| Bulk append | 100,000 | 0.701 ± 0.015 | 1.134 ± 0.010 | 0.62× |
| Small commits | 100,000 | 0.060 ± 0.002 | 0.866 ± 0.011 | 0.07× |
| Indexed update commit | 100,000 | 0.222 ± 0.005 | 0.540 ± 0.010 | 0.41× |
| Range delete commit | 100,000 | 0.170 ± 0.016 | 1.352 ± 0.219 | 0.13× |
| Update and delete rollback | 100,000 | 0.064 ± 0.003 | 1.433 ± 0.030 | 0.04× |
