# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `d6acbda205e1` with a clean working tree.

## CLI wall time

SQLite CLI 3.51.0 (`96f2e9df7e30`) and Blood SQLite (`4eb6c418d800`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.762 ± 0.141 | 2.160 ± 0.035 | 1.28× |
| Memory bulk insert | 1,000 | 3.312 ± 0.077 | 2.403 ± 0.044 | 1.38× |
| File bulk create | 1,000 | 3.762 ± 0.117 | 10.550 ± 0.510 | 0.36× |
| File bulk append | 1,000 | 3.317 ± 0.078 | 10.029 ± 0.739 | 0.33× |
| File small commits | 1,000 | 4.402 ± 0.221 | 33.602 ± 0.717 | 0.13× |
| File indexed update commit | 1,000 | 3.172 ± 0.056 | 10.761 ± 0.292 | 0.29× |
| File range delete commit | 1,000 | 3.056 ± 0.098 | 10.088 ± 0.537 | 0.30× |
| File update and delete rollback | 1,000 | 3.148 ± 0.108 | 2.456 ± 0.136 | 1.28× |
| File key hits and misses | 1,000 | 4.924 ± 0.235 | 2.784 ± 0.027 | 1.77× |
| File secondary index | 1,000 | 3.449 ± 0.287 | 2.498 ± 0.078 | 1.38× |
| File primary key ranges | 1,000 | 3.541 ± 0.153 | 2.511 ± 0.068 | 1.41× |
| File aggregate | 1,000 | 3.212 ± 0.114 | 2.298 ± 0.051 | 1.40× |
| File numeric filter | 1,000 | 3.249 ± 0.127 | 2.431 ± 0.047 | 1.34× |
| File text filter | 1,000 | 4.903 ± 0.279 | 3.497 ± 0.440 | 1.40× |
| File group by | 1,000 | 5.367 ± 0.595 | 3.614 ± 0.304 | 1.49× |
| File inner join | 1,000 | 16.469 ± 3.056 | 13.652 ± 2.421 | 1.21× |
| File sort with limit | 1,000 | 4.301 ± 0.393 | 3.027 ± 0.375 | 1.42× |
| File top 3 per team | 1,000 | 3.523 ± 0.165 | 2.521 ± 0.066 | 1.40× |
| File filtered aggregate | 1,000 | 3.114 ± 0.132 | 2.410 ± 0.089 | 1.29× |
| File date bucketing | 1,000 | 3.215 ± 0.134 | 2.409 ± 0.053 | 1.33× |
| File json extraction | 1,000 | 3.146 ± 0.092 | 2.433 ± 0.051 | 1.29× |
| File reopen and key hit | 1,000 | 2.995 ± 0.105 | 2.450 ± 0.088 | 1.22× |
| Memory bulk insert | 5,000 | 6.740 ± 0.445 | 3.983 ± 0.402 | 1.69× |
| File bulk create | 5,000 | 6.014 ± 0.141 | 11.287 ± 0.406 | 0.53× |
| File bulk append | 5,000 | 3.589 ± 0.130 | 10.389 ± 0.367 | 0.35× |
| File small commits | 5,000 | 4.486 ± 0.155 | 33.729 ± 1.002 | 0.13× |
| File indexed update commit | 5,000 | 3.597 ± 0.188 | 10.630 ± 0.270 | 0.34× |
| File range delete commit | 5,000 | 4.138 ± 0.092 | 11.001 ± 0.549 | 0.38× |
| File update and delete rollback | 5,000 | 3.237 ± 0.146 | 2.651 ± 0.036 | 1.22× |
| File key hits and misses | 5,000 | 5.276 ± 0.218 | 2.860 ± 0.087 | 1.84× |
| File secondary index | 5,000 | 3.578 ± 0.148 | 2.684 ± 0.075 | 1.33× |
| File primary key ranges | 5,000 | 3.653 ± 0.297 | 2.660 ± 0.055 | 1.37× |
| File aggregate | 5,000 | 4.489 ± 0.185 | 2.517 ± 0.034 | 1.78× |
| File numeric filter | 5,000 | 4.294 ± 0.139 | 2.675 ± 0.063 | 1.61× |
| File text filter | 5,000 | 5.133 ± 0.162 | 2.803 ± 0.030 | 1.83× |
| File group by | 5,000 | 6.220 ± 0.099 | 2.721 ± 0.067 | 2.29× |
| File inner join | 5,000 | 3.672 ± 0.132 | 2.613 ± 0.038 | 1.41× |
| File sort with limit | 5,000 | 4.287 ± 0.340 | 2.665 ± 0.090 | 1.61× |
| File top 3 per team | 5,000 | 4.977 ± 0.140 | 2.620 ± 0.044 | 1.90× |
| File filtered aggregate | 5,000 | 3.933 ± 0.176 | 2.540 ± 0.046 | 1.55× |
| File date bucketing | 5,000 | 3.542 ± 0.170 | 2.481 ± 0.058 | 1.43× |
| File json extraction | 5,000 | 3.995 ± 0.127 | 2.583 ± 0.060 | 1.55× |
| File reopen and key hit | 5,000 | 2.776 ± 0.162 | 2.278 ± 0.051 | 1.22× |
| Memory bulk insert | 20,000 | 14.848 ± 0.280 | 7.837 ± 0.086 | 1.89× |
| File bulk create | 20,000 | 15.146 ± 0.171 | 16.939 ± 0.557 | 0.89× |
| File bulk append | 20,000 | 5.724 ± 0.145 | 11.624 ± 0.735 | 0.49× |
| File small commits | 20,000 | 4.564 ± 0.336 | 35.028 ± 0.647 | 0.13× |
| File indexed update commit | 20,000 | 4.048 ± 0.185 | 11.065 ± 0.470 | 0.37× |
| File range delete commit | 20,000 | 3.903 ± 0.140 | 10.947 ± 0.557 | 0.36× |
| File update and delete rollback | 20,000 | 3.561 ± 0.177 | 3.249 ± 0.077 | 1.10× |
| File key hits and misses | 20,000 | 5.540 ± 0.263 | 3.007 ± 0.059 | 1.84× |
| File secondary index | 20,000 | 5.070 ± 0.124 | 3.642 ± 0.042 | 1.39× |
| File primary key ranges | 20,000 | 3.668 ± 0.191 | 2.774 ± 0.033 | 1.32× |
| File aggregate | 20,000 | 9.081 ± 0.203 | 3.149 ± 0.070 | 2.88× |
| File numeric filter | 20,000 | 8.626 ± 0.173 | 3.892 ± 0.088 | 2.22× |
| File text filter | 20,000 | 11.788 ± 0.229 | 4.335 ± 0.059 | 2.72× |
| File group by | 20,000 | 18.748 ± 0.173 | 4.017 ± 0.132 | 4.67× |
| File inner join | 20,000 | 3.624 ± 0.148 | 2.696 ± 0.040 | 1.34× |
| File sort with limit | 20,000 | 8.065 ± 0.615 | 3.873 ± 0.486 | 2.08× |
| File top 3 per team | 20,000 | 11.523 ± 0.288 | 3.349 ± 0.087 | 3.44× |
| File filtered aggregate | 20,000 | 7.521 ± 0.158 | 3.266 ± 0.059 | 2.30× |
| File date bucketing | 20,000 | 6.093 ± 0.121 | 3.153 ± 0.054 | 1.93× |
| File json extraction | 20,000 | 8.088 ± 0.251 | 3.681 ± 0.074 | 2.20× |
| File reopen and key hit | 20,000 | 3.027 ± 0.304 | 2.397 ± 0.075 | 1.26× |
| Memory bulk insert | 100,000 | 65.160 ± 0.293 | 31.513 ± 0.071 | 2.07× |
| File bulk create | 100,000 | 68.238 ± 0.897 | 46.643 ± 1.086 | 1.46× |
| File bulk append | 100,000 | 9.108 ± 0.246 | 17.021 ± 0.364 | 0.54× |
| File small commits | 100,000 | 5.949 ± 0.133 | 47.003 ± 1.070 | 0.13× |
| File indexed update commit | 100,000 | 5.905 ± 0.114 | 17.333 ± 0.346 | 0.34× |
| File range delete commit | 100,000 | 5.827 ± 0.226 | 17.545 ± 0.351 | 0.33× |
| File update and delete rollback | 100,000 | 4.877 ± 0.090 | 6.998 ± 0.139 | 0.70× |
| File key hits and misses | 100,000 | 5.923 ± 0.226 | 3.197 ± 0.068 | 1.85× |
| File secondary index | 100,000 | 13.271 ± 0.265 | 9.153 ± 0.101 | 1.45× |
| File primary key ranges | 100,000 | 4.313 ± 0.233 | 3.039 ± 0.019 | 1.42× |
| File aggregate | 100,000 | 35.184 ± 0.457 | 6.916 ± 0.202 | 5.09× |
| File numeric filter | 100,000 | 32.261 ± 0.197 | 10.370 ± 0.095 | 3.11× |
| File text filter | 100,000 | 47.660 ± 0.526 | 13.044 ± 0.096 | 3.65× |
| File group by | 100,000 | 93.606 ± 0.330 | 10.144 ± 0.223 | 9.23× |
| File inner join | 100,000 | 3.957 ± 0.327 | 2.908 ± 0.039 | 1.36× |
| File sort with limit | 100,000 | 23.263 ± 0.320 | 7.898 ± 0.111 | 2.95× |
| File top 3 per team | 100,000 | 50.762 ± 0.456 | 7.552 ± 0.221 | 6.72× |
| File filtered aggregate | 100,000 | 29.948 ± 0.172 | 7.500 ± 0.172 | 3.99× |
| File date bucketing | 100,000 | 19.463 ± 0.127 | 6.832 ± 0.171 | 2.85× |
| File json extraction | 100,000 | 28.491 ± 0.303 | 9.019 ± 0.130 | 3.16× |
| File reopen and key hit | 100,000 | 3.414 ± 0.260 | 2.596 ± 0.030 | 1.32× |

## Steady-state SQL time

SQLite library 3.51.0 (`effafafbeea4`) and Blood SQLite (`4eb6c418d800`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.434 ± 0.021 | 0.309 ± 0.015 | 1.40× |
| Secondary index | 1,000 | 0.086 ± 0.003 | 0.056 ± 0.004 | 1.52× |
| Primary key ranges | 1,000 | 0.178 ± 0.002 | 0.113 ± 0.002 | 1.57× |
| Aggregate | 1,000 | 0.253 ± 0.004 | 0.038 ± 0.002 | 6.68× |
| Numeric filter | 1,000 | 0.268 ± 0.002 | 0.063 ± 0.003 | 4.27× |
| Text filter | 1,000 | 0.384 ± 0.003 | 0.084 ± 0.003 | 4.55× |
| Group by | 1,000 | 0.594 ± 0.006 | 0.115 ± 0.002 | 5.15× |
| Inner join | 1,000 | 0.242 ± 0.004 | 0.134 ± 0.002 | 1.81× |
| Sort with limit | 1,000 | 0.364 ± 0.008 | 0.090 ± 0.002 | 4.05× |
| Top 3 per team | 1,000 | 0.365 ± 0.004 | 0.058 ± 0.002 | 6.32× |
| Filtered aggregate | 1,000 | 0.190 ± 0.001 | 0.049 ± 0.004 | 3.91× |
| Date bucketing | 1,000 | 0.136 ± 0.002 | 0.028 ± 0.002 | 4.90× |
| JSON extraction | 1,000 | 0.217 ± 0.004 | 0.034 ± 0.003 | 6.35× |
| Bulk append | 1,000 | 0.135 ± 0.004 | 0.053 ± 0.002 | 2.55× |
| Small commits | 1,000 | 0.030 ± 0.001 | 0.027 ± 0.001 | 1.10× |
| Indexed update commit | 1,000 | 0.068 ± 0.003 | 0.032 ± 0.002 | 2.14× |
| Range delete commit | 1,000 | 0.038 ± 0.002 | 0.022 ± 0.001 | 1.78× |
| Update and delete rollback | 1,000 | 0.035 ± 0.002 | 0.030 ± 0.003 | 1.14× |
| Key hits and misses | 5,000 | 0.423 ± 0.007 | 0.284 ± 0.002 | 1.49× |
| Secondary index | 5,000 | 0.245 ± 0.009 | 0.082 ± 0.002 | 2.99× |
| Primary key ranges | 5,000 | 0.185 ± 0.003 | 0.111 ± 0.002 | 1.66× |
| Aggregate | 5,000 | 1.250 ± 0.015 | 0.091 ± 0.002 | 13.72× |
| Numeric filter | 5,000 | 1.308 ± 0.029 | 0.176 ± 0.003 | 7.44× |
| Text filter | 5,000 | 1.900 ± 0.011 | 0.296 ± 0.001 | 6.43× |
| Group by | 5,000 | 3.127 ± 0.029 | 0.307 ± 0.005 | 10.17× |
| Inner join | 5,000 | 0.251 ± 0.006 | 0.132 ± 0.001 | 1.90× |
| Sort with limit | 5,000 | 1.127 ± 0.017 | 0.164 ± 0.004 | 6.88× |
| Top 3 per team | 5,000 | 1.846 ± 0.032 | 0.114 ± 0.003 | 16.26× |
| Filtered aggregate | 5,000 | 0.922 ± 0.007 | 0.098 ± 0.002 | 9.37× |
| Date bucketing | 5,000 | 0.636 ± 0.017 | 0.063 ± 0.002 | 10.16× |
| JSON extraction | 5,000 | 1.050 ± 0.007 | 0.104 ± 0.002 | 10.04× |
| Bulk append | 5,000 | 0.168 ± 0.007 | 0.044 ± 0.002 | 3.81× |
| Small commits | 5,000 | 0.046 ± 0.002 | 0.031 ± 0.003 | 1.48× |
| Indexed update commit | 5,000 | 0.143 ± 0.005 | 0.057 ± 0.002 | 2.51× |
| Range delete commit | 5,000 | 0.076 ± 0.003 | 0.035 ± 0.003 | 2.15× |
| Update and delete rollback | 5,000 | 0.042 ± 0.004 | 0.031 ± 0.003 | 1.36× |
| Key hits and misses | 20,000 | 0.462 ± 0.004 | 0.295 ± 0.007 | 1.56× |
| Secondary index | 20,000 | 0.975 ± 0.004 | 0.240 ± 0.002 | 4.06× |
| Primary key ranges | 20,000 | 0.199 ± 0.006 | 0.118 ± 0.003 | 1.68× |
| Aggregate | 20,000 | 5.112 ± 0.059 | 0.336 ± 0.012 | 15.21× |
| Numeric filter | 20,000 | 5.236 ± 0.034 | 0.652 ± 0.010 | 8.03× |
| Text filter | 20,000 | 7.628 ± 0.025 | 1.179 ± 0.008 | 6.47× |
| Group by | 20,000 | 14.521 ± 0.077 | 1.125 ± 0.029 | 12.90× |
| Inner join | 20,000 | 0.267 ± 0.006 | 0.135 ± 0.002 | 1.98× |
| Sort with limit | 20,000 | 3.760 ± 0.030 | 0.383 ± 0.007 | 9.83× |
| Top 3 per team | 20,000 | 7.684 ± 0.035 | 0.361 ± 0.007 | 21.27× |
| Filtered aggregate | 20,000 | 4.248 ± 0.043 | 0.345 ± 0.011 | 12.32× |
| Date bucketing | 20,000 | 2.613 ± 0.029 | 0.218 ± 0.003 | 12.00× |
| JSON extraction | 20,000 | 4.305 ± 0.021 | 0.396 ± 0.004 | 10.86× |
| Bulk append | 20,000 | 0.259 ± 0.016 | 0.050 ± 0.003 | 5.18× |
| Small commits | 20,000 | 0.057 ± 0.003 | 0.034 ± 0.003 | 1.69× |
| Indexed update commit | 20,000 | 0.165 ± 0.004 | 0.065 ± 0.002 | 2.54× |
| Range delete commit | 20,000 | 0.096 ± 0.006 | 0.048 ± 0.002 | 1.98× |
| Update and delete rollback | 20,000 | 0.051 ± 0.004 | 0.035 ± 0.004 | 1.45× |
| Key hits and misses | 100,000 | 0.487 ± 0.003 | 0.355 ± 0.015 | 1.37× |
| Secondary index | 100,000 | 5.165 ± 0.042 | 2.154 ± 0.108 | 2.40× |
| Primary key ranges | 100,000 | 0.208 ± 0.004 | 0.143 ± 0.004 | 1.46× |
| Aggregate | 100,000 | 25.726 ± 0.362 | 4.246 ± 0.082 | 6.06× |
| Numeric filter | 100,000 | 27.343 ± 0.056 | 7.169 ± 0.550 | 3.81× |
| Text filter | 100,000 | 38.604 ± 0.398 | 11.100 ± 0.179 | 3.48× |
| Group by | 100,000 | 84.788 ± 0.332 | 10.169 ± 0.339 | 8.34× |
| Inner join | 100,000 | 0.269 ± 0.005 | 0.154 ± 0.008 | 1.75× |
| Sort with limit | 100,000 | 17.939 ± 0.107 | 2.891 ± 0.059 | 6.21× |
| Top 3 per team | 100,000 | 42.614 ± 0.320 | 3.131 ± 0.205 | 13.61× |
| Filtered aggregate | 100,000 | 23.933 ± 0.169 | 3.572 ± 0.117 | 6.70× |
| Date bucketing | 100,000 | 13.659 ± 0.048 | 1.966 ± 0.056 | 6.95× |
| JSON extraction | 100,000 | 21.628 ± 0.224 | 2.476 ± 0.077 | 8.73× |
| Bulk append | 100,000 | 0.632 ± 0.006 | 0.344 ± 0.009 | 1.84× |
| Small commits | 100,000 | 0.056 ± 0.005 | 0.048 ± 0.001 | 1.16× |
| Indexed update commit | 100,000 | 0.217 ± 0.006 | 0.108 ± 0.007 | 2.02× |
| Range delete commit | 100,000 | 0.149 ± 0.002 | 0.135 ± 0.009 | 1.11× |
| Update and delete rollback | 100,000 | 0.068 ± 0.003 | 0.053 ± 0.006 | 1.28× |
