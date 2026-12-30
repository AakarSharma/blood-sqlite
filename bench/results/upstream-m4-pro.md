# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fb1f45d9a2fd` with a clean working tree.

## CLI wall time

SQLite CLI 3.55.0 (`34fc8403d2db`) and Blood SQLite (`69ae6aa057bf`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.113 ± 0.027 | 1.955 ± 0.044 | 1.08× |
| Memory bulk insert | 1,000 | 2.720 ± 0.020 | 2.666 ± 0.022 | 1.02× |
| File bulk create | 1,000 | 3.164 ± 0.111 | 10.730 ± 0.355 | 0.29× |
| File bulk append | 1,000 | 2.911 ± 0.118 | 9.695 ± 0.608 | 0.30× |
| File small commits | 1,000 | 4.165 ± 0.173 | 34.690 ± 0.734 | 0.12× |
| File indexed update commit | 1,000 | 2.818 ± 0.050 | 10.047 ± 0.623 | 0.28× |
| File range delete commit | 1,000 | 2.734 ± 0.072 | 9.728 ± 0.574 | 0.28× |
| File update and delete rollback | 1,000 | 2.580 ± 0.035 | 2.320 ± 0.011 | 1.11× |
| File key hits and misses | 1,000 | 4.068 ± 0.028 | 2.653 ± 0.026 | 1.53× |
| File secondary index | 1,000 | 2.577 ± 0.027 | 2.249 ± 0.035 | 1.15× |
| File primary key ranges | 1,000 | 2.806 ± 0.019 | 2.447 ± 0.030 | 1.15× |
| File aggregate | 1,000 | 2.564 ± 0.048 | 2.547 ± 0.049 | 1.01× |
| File numeric filter | 1,000 | 2.935 ± 0.314 | 2.713 ± 0.054 | 1.08× |
| File text filter | 1,000 | 3.277 ± 0.083 | 3.469 ± 0.036 | 0.94× |
| File group by | 1,000 | 3.427 ± 0.050 | 2.989 ± 0.031 | 1.15× |
| File inner join | 1,000 | 3.603 ± 0.098 | 3.102 ± 0.065 | 1.16× |
| File sort with limit | 1,000 | 2.786 ± 0.019 | 2.624 ± 0.044 | 1.06× |
| File top 3 per team | 1,000 | 2.764 ± 0.028 | 2.705 ± 0.032 | 1.02× |
| File filtered aggregate | 1,000 | 2.614 ± 0.074 | 2.413 ± 0.041 | 1.08× |
| File date bucketing | 1,000 | 2.496 ± 0.027 | 2.496 ± 0.047 | 1.00× |
| File json extraction | 1,000 | 3.190 ± 0.121 | 3.440 ± 0.279 | 0.93× |
| File reopen and key hit | 1,000 | 2.324 ± 0.030 | 2.166 ± 0.048 | 1.07× |
| Memory bulk insert | 5,000 | 4.593 ± 0.046 | 5.383 ± 0.030 | 0.85× |
| File bulk create | 5,000 | 4.959 ± 0.047 | 13.348 ± 0.286 | 0.37× |
| File bulk append | 5,000 | 3.112 ± 0.047 | 10.805 ± 0.615 | 0.29× |
| File small commits | 5,000 | 3.944 ± 0.146 | 33.420 ± 0.616 | 0.12× |
| File indexed update commit | 5,000 | 2.947 ± 0.039 | 10.925 ± 0.476 | 0.27× |
| File range delete commit | 5,000 | 2.803 ± 0.021 | 11.301 ± 0.399 | 0.25× |
| File update and delete rollback | 5,000 | 2.690 ± 0.038 | 2.892 ± 0.027 | 0.93× |
| File key hits and misses | 5,000 | 4.120 ± 0.047 | 2.685 ± 0.041 | 1.53× |
| File secondary index | 5,000 | 2.903 ± 0.031 | 2.632 ± 0.049 | 1.10× |
| File primary key ranges | 5,000 | 2.863 ± 0.058 | 2.543 ± 0.014 | 1.13× |
| File aggregate | 5,000 | 3.501 ± 0.042 | 4.306 ± 0.032 | 0.81× |
| File numeric filter | 5,000 | 3.619 ± 0.044 | 4.948 ± 0.026 | 0.73× |
| File text filter | 5,000 | 4.233 ± 0.095 | 6.434 ± 0.029 | 0.66× |
| File group by | 5,000 | 5.231 ± 0.031 | 4.388 ± 0.030 | 1.19× |
| File inner join | 5,000 | 2.972 ± 0.038 | 2.607 ± 0.014 | 1.14× |
| File sort with limit | 5,000 | 3.441 ± 0.044 | 3.461 ± 0.044 | 0.99× |
| File top 3 per team | 5,000 | 4.038 ± 0.047 | 4.910 ± 0.051 | 0.82× |
| File filtered aggregate | 5,000 | 3.262 ± 0.071 | 3.326 ± 0.067 | 0.98× |
| File date bucketing | 5,000 | 3.022 ± 0.018 | 3.633 ± 0.050 | 0.83× |
| File json extraction | 5,000 | 3.333 ± 0.036 | 4.433 ± 0.060 | 0.75× |
| File reopen and key hit | 5,000 | 2.308 ± 0.033 | 2.138 ± 0.039 | 1.08× |
| Memory bulk insert | 20,000 | 11.877 ± 0.098 | 16.307 ± 0.189 | 0.73× |
| File bulk create | 20,000 | 12.410 ± 0.113 | 24.870 ± 0.461 | 0.50× |
| File bulk append | 20,000 | 3.887 ± 0.158 | 14.948 ± 0.328 | 0.26× |
| File small commits | 20,000 | 4.716 ± 0.321 | 41.055 ± 0.769 | 0.11× |
| File indexed update commit | 20,000 | 3.924 ± 0.486 | 14.828 ± 0.895 | 0.26× |
| File range delete commit | 20,000 | 4.402 ± 0.588 | 16.096 ± 0.695 | 0.27× |
| File update and delete rollback | 20,000 | 4.275 ± 0.210 | 6.470 ± 0.319 | 0.66× |
| File key hits and misses | 20,000 | 5.222 ± 0.553 | 3.739 ± 0.700 | 1.40× |
| File secondary index | 20,000 | 5.349 ± 0.173 | 5.562 ± 0.259 | 0.96× |
| File primary key ranges | 20,000 | 3.738 ± 0.156 | 3.510 ± 0.267 | 1.06× |
| File aggregate | 20,000 | 8.528 ± 0.290 | 13.003 ± 0.154 | 0.66× |
| File numeric filter | 20,000 | 8.944 ± 0.261 | 15.938 ± 0.321 | 0.56× |
| File text filter | 20,000 | 10.680 ± 0.293 | 20.974 ± 0.280 | 0.51× |
| File group by | 20,000 | 16.906 ± 0.407 | 11.834 ± 0.266 | 1.43× |
| File inner join | 20,000 | 3.295 ± 0.080 | 2.956 ± 0.073 | 1.11× |
| File sort with limit | 20,000 | 6.519 ± 0.253 | 7.601 ± 0.335 | 0.86× |
| File top 3 per team | 20,000 | 9.631 ± 0.237 | 14.796 ± 0.219 | 0.65× |
| File filtered aggregate | 20,000 | 6.420 ± 0.107 | 7.059 ± 0.054 | 0.91× |
| File date bucketing | 20,000 | 5.284 ± 0.133 | 8.646 ± 0.152 | 0.61× |
| File json extraction | 20,000 | 6.606 ± 0.105 | 11.960 ± 0.069 | 0.55× |
| File reopen and key hit | 20,000 | 2.459 ± 0.022 | 2.320 ± 0.032 | 1.06× |
| Memory bulk insert | 100,000 | 55.874 ± 0.423 | 79.838 ± 0.289 | 0.70× |
| File bulk create | 100,000 | 57.335 ± 0.232 | 91.734 ± 1.433 | 0.63× |
| File bulk append | 100,000 | 6.711 ± 0.158 | 36.901 ± 0.561 | 0.18× |
| File small commits | 100,000 | 4.727 ± 0.159 | 77.062 ± 1.769 | 0.06× |
| File indexed update commit | 100,000 | 4.955 ± 0.245 | 36.618 ± 0.341 | 0.14× |
| File range delete commit | 100,000 | 5.107 ± 0.293 | 38.196 ± 1.468 | 0.13× |
| File update and delete rollback | 100,000 | 3.946 ± 0.110 | 24.055 ± 1.586 | 0.16× |
| File key hits and misses | 100,000 | 5.158 ± 0.221 | 3.621 ± 0.226 | 1.42× |
| File secondary index | 100,000 | 17.245 ± 0.170 | 13.526 ± 0.195 | 1.27× |
| File primary key ranges | 100,000 | 3.752 ± 0.126 | 3.779 ± 0.294 | 0.99× |
| File aggregate | 100,000 | 29.034 ± 0.365 | 64.261 ± 2.714 | 0.45× |
| File numeric filter | 100,000 | 31.143 ± 0.198 | 69.079 ± 0.302 | 0.45× |
| File text filter | 100,000 | 42.714 ± 0.238 | 111.016 ± 1.423 | 0.38× |
| File group by | 100,000 | 101.068 ± 1.528 | 58.593 ± 0.367 | 1.72× |
| File inner join | 100,000 | 3.399 ± 0.087 | 3.456 ± 0.233 | 0.98× |
| File sort with limit | 100,000 | 21.488 ± 0.199 | 31.715 ± 0.267 | 0.68× |
| File top 3 per team | 100,000 | 46.097 ± 0.962 | 107.410 ± 7.592 | 0.43× |
| File filtered aggregate | 100,000 | 31.377 ± 0.983 | 36.392 ± 0.684 | 0.86× |
| File date bucketing | 100,000 | 21.154 ± 0.112 | 42.974 ± 0.344 | 0.49× |
| File json extraction | 100,000 | 23.883 ± 0.390 | 58.738 ± 0.320 | 0.41× |
| File reopen and key hit | 100,000 | 3.035 ± 0.106 | 3.140 ± 0.221 | 0.97× |

## Steady-state SQL time

SQLite library 3.55.0 (`a5b51c3813d5`) and Blood SQLite (`69ae6aa057bf`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.325 ± 0.003 | 0.319 ± 0.002 | 1.02× |
| Secondary index | 1,000 | 0.079 ± 0.001 | 0.063 ± 0.001 | 1.26× |
| Primary key ranges | 1,000 | 0.218 ± 0.003 | 0.218 ± 0.002 | 1.00× |
| Aggregate | 1,000 | 0.227 ± 0.003 | 0.303 ± 0.004 | 0.75× |
| Numeric filter | 1,000 | 0.247 ± 0.002 | 0.451 ± 0.005 | 0.55× |
| Text filter | 1,000 | 0.367 ± 0.004 | 0.733 ± 0.012 | 0.50× |
| Group by | 1,000 | 0.582 ± 0.015 | 0.362 ± 0.005 | 1.61× |
| Inner join | 1,000 | 0.281 ± 0.002 | 0.315 ± 0.006 | 0.89× |
| Sort with limit | 1,000 | 0.337 ± 0.005 | 0.284 ± 0.005 | 1.19× |
| Top 3 per team | 1,000 | 0.339 ± 0.004 | 0.375 ± 0.006 | 0.90× |
| Filtered aggregate | 1,000 | 0.174 ± 0.002 | 0.122 ± 0.001 | 1.42× |
| Date bucketing | 1,000 | 0.128 ± 0.001 | 0.180 ± 0.004 | 0.71× |
| JSON extraction | 1,000 | 0.200 ± 0.003 | 0.330 ± 0.004 | 0.60× |
| Bulk append | 1,000 | 0.140 ± 0.000 | 0.139 ± 0.001 | 1.01× |
| Small commits | 1,000 | 0.036 ± 0.001 | 0.030 ± 0.001 | 1.18× |
| Indexed update commit | 1,000 | 0.072 ± 0.001 | 0.040 ± 0.002 | 1.78× |
| Range delete commit | 1,000 | 0.041 ± 0.000 | 0.028 ± 0.001 | 1.49× |
| Update and delete rollback | 1,000 | 0.041 ± 0.001 | 0.043 ± 0.001 | 0.94× |
| Key hits and misses | 5,000 | 0.347 ± 0.006 | 0.339 ± 0.006 | 1.02× |
| Secondary index | 5,000 | 0.264 ± 0.008 | 0.183 ± 0.005 | 1.44× |
| Primary key ranges | 5,000 | 0.226 ± 0.005 | 0.238 ± 0.006 | 0.95× |
| Aggregate | 5,000 | 1.230 ± 0.043 | 1.638 ± 0.040 | 0.75× |
| Numeric filter | 5,000 | 1.220 ± 0.013 | 2.259 ± 0.056 | 0.54× |
| Text filter | 5,000 | 1.867 ± 0.058 | 3.968 ± 0.041 | 0.47× |
| Group by | 5,000 | 2.958 ± 0.040 | 1.723 ± 0.054 | 1.72× |
| Inner join | 5,000 | 0.297 ± 0.005 | 0.331 ± 0.003 | 0.90× |
| Sort with limit | 5,000 | 1.044 ± 0.021 | 0.734 ± 0.030 | 1.42× |
| Top 3 per team | 5,000 | 1.696 ± 0.028 | 2.121 ± 0.047 | 0.80× |
| Filtered aggregate | 5,000 | 0.859 ± 0.017 | 0.543 ± 0.011 | 1.58× |
| Date bucketing | 5,000 | 0.616 ± 0.025 | 0.908 ± 0.022 | 0.68× |
| JSON extraction | 5,000 | 1.029 ± 0.029 | 1.793 ± 0.087 | 0.57× |
| Bulk append | 5,000 | 0.199 ± 0.007 | 0.196 ± 0.002 | 1.01× |
| Small commits | 5,000 | 0.055 ± 0.003 | 0.078 ± 0.005 | 0.70× |
| Indexed update commit | 5,000 | 0.159 ± 0.003 | 0.097 ± 0.003 | 1.63× |
| Range delete commit | 5,000 | 0.087 ± 0.001 | 0.074 ± 0.002 | 1.17× |
| Update and delete rollback | 5,000 | 0.055 ± 0.003 | 0.096 ± 0.005 | 0.58× |
| Key hits and misses | 20,000 | 0.366 ± 0.022 | 0.440 ± 0.030 | 0.83× |
| Secondary index | 20,000 | 1.042 ± 0.009 | 0.747 ± 0.059 | 1.39× |
| Primary key ranges | 20,000 | 0.247 ± 0.004 | 0.246 ± 0.007 | 1.01× |
| Aggregate | 20,000 | 4.625 ± 0.068 | 6.396 ± 0.054 | 0.72× |
| Numeric filter | 20,000 | 4.894 ± 0.032 | 9.140 ± 0.088 | 0.54× |
| Text filter | 20,000 | 7.394 ± 0.069 | 15.806 ± 0.171 | 0.47× |
| Group by | 20,000 | 13.938 ± 0.100 | 6.722 ± 0.070 | 2.07× |
| Inner join | 20,000 | 0.306 ± 0.006 | 0.345 ± 0.005 | 0.89× |
| Sort with limit | 20,000 | 3.485 ± 0.052 | 2.308 ± 0.095 | 1.51× |
| Top 3 per team | 20,000 | 6.944 ± 0.075 | 9.272 ± 0.087 | 0.75× |
| Filtered aggregate | 20,000 | 4.069 ± 0.147 | 2.185 ± 0.069 | 1.86× |
| Date bucketing | 20,000 | 2.525 ± 0.044 | 3.660 ± 0.070 | 0.69× |
| JSON extraction | 20,000 | 4.037 ± 0.021 | 6.905 ± 0.013 | 0.58× |
| Bulk append | 20,000 | 0.273 ± 0.009 | 0.313 ± 0.005 | 0.87× |
| Small commits | 20,000 | 0.061 ± 0.001 | 0.205 ± 0.006 | 0.30× |
| Indexed update commit | 20,000 | 0.172 ± 0.005 | 0.147 ± 0.002 | 1.17× |
| Range delete commit | 20,000 | 0.110 ± 0.002 | 0.186 ± 0.004 | 0.59× |
| Update and delete rollback | 20,000 | 0.058 ± 0.002 | 0.253 ± 0.004 | 0.23× |
| Key hits and misses | 100,000 | 0.409 ± 0.028 | 0.503 ± 0.018 | 0.81× |
| Secondary index | 100,000 | 5.543 ± 0.081 | 12.109 ± 0.817 | 0.46× |
| Primary key ranges | 100,000 | 0.272 ± 0.011 | 0.345 ± 0.012 | 0.79× |
| Aggregate | 100,000 | 23.643 ± 0.292 | 47.180 ± 0.766 | 0.50× |
| Numeric filter | 100,000 | 25.245 ± 0.249 | 51.244 ± 0.524 | 0.49× |
| Text filter | 100,000 | 37.790 ± 0.236 | 100.095 ± 1.544 | 0.38× |
| Group by | 100,000 | 102.652 ± 1.152 | 50.138 ± 0.918 | 2.05× |
| Inner join | 100,000 | 0.338 ± 0.018 | 0.402 ± 0.012 | 0.84× |
| Sort with limit | 100,000 | 17.013 ± 0.400 | 13.087 ± 1.714 | 1.30× |
| Top 3 per team | 100,000 | 43.998 ± 0.447 | 119.915 ± 3.282 | 0.37× |
| Filtered aggregate | 100,000 | 28.148 ± 0.521 | 12.840 ± 0.233 | 2.19× |
| Date bucketing | 100,000 | 16.448 ± 0.134 | 19.831 ± 0.188 | 0.83× |
| JSON extraction | 100,000 | 21.162 ± 0.247 | 35.915 ± 0.213 | 0.59× |
| Bulk append | 100,000 | 0.743 ± 0.033 | 1.782 ± 0.234 | 0.42× |
| Small commits | 100,000 | 0.086 ± 0.009 | 0.904 ± 0.036 | 0.10× |
| Indexed update commit | 100,000 | 0.277 ± 0.022 | 1.060 ± 0.132 | 0.26× |
| Range delete commit | 100,000 | 0.211 ± 0.007 | 1.378 ± 0.087 | 0.15× |
| Update and delete rollback | 100,000 | 0.100 ± 0.004 | 2.261 ± 0.336 | 0.04× |
