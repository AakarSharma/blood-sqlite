# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `1a2363ad1717` with a clean working tree.

## CLI wall time

SQLite CLI 3.53.4 (`7cb4106f0c7f`) and Blood SQLite (`4c5b47b03471`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 3.575 ± 0.122 | 2.961 ± 0.154 | 1.21× |
| Memory bulk insert | 1,000 | 4.791 ± 0.365 | 4.212 ± 0.195 | 1.14× |
| File bulk create | 1,000 | 5.379 ± 0.165 | 13.856 ± 0.785 | 0.39× |
| File bulk append | 1,000 | 5.116 ± 0.210 | 13.613 ± 0.637 | 0.38× |
| File small commits | 1,000 | 5.222 ± 0.467 | 34.459 ± 1.150 | 0.15× |
| File indexed update commit | 1,000 | 5.008 ± 0.284 | 11.262 ± 0.266 | 0.44× |
| File range delete commit | 1,000 | 4.431 ± 0.254 | 11.594 ± 0.286 | 0.38× |
| File update and delete rollback | 1,000 | 4.103 ± 0.179 | 3.276 ± 0.217 | 1.25× |
| File key hits and misses | 1,000 | 6.257 ± 0.105 | 4.035 ± 0.093 | 1.55× |
| File secondary index | 1,000 | 4.196 ± 0.198 | 3.160 ± 0.246 | 1.33× |
| File primary key ranges | 1,000 | 4.312 ± 0.085 | 3.326 ± 0.171 | 1.30× |
| File aggregate | 1,000 | 3.934 ± 0.120 | 3.615 ± 0.173 | 1.09× |
| File numeric filter | 1,000 | 4.056 ± 0.224 | 3.786 ± 0.094 | 1.07× |
| File text filter | 1,000 | 4.263 ± 0.073 | 4.288 ± 0.263 | 0.99× |
| File group by | 1,000 | 4.930 ± 0.115 | 3.890 ± 0.200 | 1.27× |
| File inner join | 1,000 | 4.650 ± 0.160 | 3.799 ± 0.125 | 1.22× |
| File sort with limit | 1,000 | 4.579 ± 0.166 | 3.962 ± 0.101 | 1.16× |
| File reopen and key hit | 1,000 | 3.665 ± 0.206 | 3.355 ± 0.306 | 1.09× |
| Memory bulk insert | 5,000 | 7.432 ± 0.223 | 7.488 ± 0.211 | 0.99× |
| File bulk create | 5,000 | 8.144 ± 0.082 | 15.839 ± 0.385 | 0.51× |
| File bulk append | 5,000 | 5.449 ± 0.120 | 13.005 ± 0.217 | 0.42× |
| File small commits | 5,000 | 5.779 ± 0.090 | 38.734 ± 1.635 | 0.15× |
| File indexed update commit | 5,000 | 5.213 ± 0.154 | 13.165 ± 0.544 | 0.40× |
| File range delete commit | 5,000 | 4.927 ± 0.130 | 12.924 ± 0.295 | 0.38× |
| File update and delete rollback | 5,000 | 4.486 ± 0.181 | 4.579 ± 0.127 | 0.98× |
| File key hits and misses | 5,000 | 6.559 ± 0.163 | 4.178 ± 0.113 | 1.57× |
| File secondary index | 5,000 | 4.942 ± 0.192 | 4.091 ± 0.220 | 1.21× |
| File primary key ranges | 5,000 | 5.403 ± 0.202 | 4.272 ± 0.129 | 1.26× |
| File aggregate | 5,000 | 6.011 ± 0.125 | 6.160 ± 0.251 | 0.98× |
| File numeric filter | 5,000 | 5.999 ± 0.119 | 7.160 ± 0.295 | 0.84× |
| File text filter | 5,000 | 6.814 ± 0.180 | 8.715 ± 0.179 | 0.78× |
| File group by | 5,000 | 7.928 ± 0.064 | 7.217 ± 0.208 | 1.10× |
| File inner join | 5,000 | 5.077 ± 0.064 | 4.037 ± 0.286 | 1.26× |
| File sort with limit | 5,000 | 5.611 ± 0.088 | 5.302 ± 0.220 | 1.06× |
| File reopen and key hit | 5,000 | 4.134 ± 0.172 | 3.415 ± 0.230 | 1.21× |
| Memory bulk insert | 20,000 | 17.098 ± 0.281 | 19.097 ± 0.284 | 0.90× |
| File bulk create | 20,000 | 17.583 ± 0.180 | 31.355 ± 0.729 | 0.56× |
| File bulk append | 20,000 | 6.183 ± 0.145 | 19.149 ± 0.572 | 0.32× |
| File small commits | 20,000 | 6.016 ± 0.131 | 47.599 ± 1.520 | 0.13× |
| File indexed update commit | 20,000 | 5.341 ± 0.184 | 18.156 ± 0.393 | 0.29× |
| File range delete commit | 20,000 | 5.327 ± 0.223 | 18.795 ± 0.438 | 0.28× |
| File update and delete rollback | 20,000 | 4.940 ± 0.149 | 8.662 ± 0.235 | 0.57× |
| File key hits and misses | 20,000 | 6.570 ± 0.066 | 4.322 ± 0.125 | 1.52× |
| File secondary index | 20,000 | 6.132 ± 0.131 | 5.837 ± 0.161 | 1.05× |
| File primary key ranges | 20,000 | 4.840 ± 0.098 | 4.060 ± 0.225 | 1.19× |
| File aggregate | 20,000 | 10.629 ± 0.179 | 14.720 ± 0.529 | 0.72× |
| File numeric filter | 20,000 | 10.407 ± 0.307 | 18.387 ± 0.666 | 0.57× |
| File text filter | 20,000 | 13.307 ± 0.143 | 24.203 ± 0.408 | 0.55× |
| File group by | 20,000 | 20.689 ± 0.226 | 18.589 ± 0.115 | 1.11× |
| File inner join | 20,000 | 4.618 ± 0.149 | 3.863 ± 0.155 | 1.20× |
| File sort with limit | 20,000 | 8.559 ± 0.093 | 9.814 ± 0.253 | 0.87× |
| File reopen and key hit | 20,000 | 3.756 ± 0.195 | 3.252 ± 0.168 | 1.15× |
| Memory bulk insert | 100,000 | 71.828 ± 0.272 | 83.784 ± 1.221 | 0.86× |
| File bulk create | 100,000 | 74.074 ± 0.571 | 102.408 ± 0.639 | 0.72× |
| File bulk append | 100,000 | 8.921 ± 0.144 | 50.592 ± 0.481 | 0.18× |
| File small commits | 100,000 | 6.457 ± 0.201 | 103.587 ± 1.554 | 0.06× |
| File indexed update commit | 100,000 | 6.210 ± 0.179 | 47.702 ± 0.885 | 0.13× |
| File range delete commit | 100,000 | 5.739 ± 0.367 | 48.544 ± 1.382 | 0.12× |
| File update and delete rollback | 100,000 | 4.406 ± 0.075 | 28.310 ± 0.348 | 0.16× |
| File key hits and misses | 100,000 | 5.587 ± 0.291 | 3.472 ± 0.060 | 1.61× |
| File secondary index | 100,000 | 19.724 ± 0.357 | 13.787 ± 0.255 | 1.43× |
| File primary key ranges | 100,000 | 4.380 ± 0.358 | 4.132 ± 0.137 | 1.06× |
| File aggregate | 100,000 | 34.952 ± 0.397 | 70.947 ± 2.570 | 0.49× |
| File numeric filter | 100,000 | 35.110 ± 0.465 | 76.561 ± 0.396 | 0.46× |
| File text filter | 100,000 | 50.060 ± 1.050 | 127.069 ± 1.014 | 0.39× |
| File group by | 100,000 | 110.893 ± 0.489 | 82.620 ± 1.643 | 1.34× |
| File inner join | 100,000 | 4.181 ± 0.455 | 3.504 ± 0.126 | 1.19× |
| File sort with limit | 100,000 | 26.569 ± 1.126 | 38.748 ± 1.789 | 0.69× |
| File reopen and key hit | 100,000 | 3.455 ± 0.145 | 3.225 ± 0.064 | 1.07× |

## Steady-state SQL time

SQLite library 3.53.4 (`2ecda4b1df06`) and Blood SQLite (`4c5b47b03471`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.422 ± 0.003 | 0.312 ± 0.006 | 1.35× |
| Secondary index | 1,000 | 0.088 ± 0.002 | 0.061 ± 0.003 | 1.43× |
| Primary key ranges | 1,000 | 0.251 ± 0.009 | 0.234 ± 0.001 | 1.07× |
| Aggregate | 1,000 | 0.295 ± 0.011 | 0.289 ± 0.006 | 1.02× |
| Numeric filter | 1,000 | 0.304 ± 0.010 | 0.461 ± 0.010 | 0.66× |
| Text filter | 1,000 | 0.462 ± 0.009 | 0.774 ± 0.011 | 0.60× |
| Group by | 1,000 | 0.699 ± 0.011 | 0.630 ± 0.035 | 1.11× |
| Inner join | 1,000 | 0.317 ± 0.007 | 0.335 ± 0.007 | 0.95× |
| Sort with limit | 1,000 | 0.393 ± 0.005 | 0.292 ± 0.006 | 1.35× |
| Bulk append | 1,000 | 0.155 ± 0.006 | 0.140 ± 0.003 | 1.11× |
| Small commits | 1,000 | 0.040 ± 0.002 | 0.035 ± 0.002 | 1.14× |
| Indexed update commit | 1,000 | 0.075 ± 0.002 | 0.046 ± 0.002 | 1.65× |
| Range delete commit | 1,000 | 0.040 ± 0.001 | 0.033 ± 0.001 | 1.23× |
| Update and delete rollback | 1,000 | 0.041 ± 0.001 | 0.047 ± 0.002 | 0.87× |
| Key hits and misses | 5,000 | 0.425 ± 0.005 | 0.303 ± 0.005 | 1.40× |
| Secondary index | 5,000 | 0.292 ± 0.006 | 0.171 ± 0.008 | 1.71× |
| Primary key ranges | 5,000 | 0.255 ± 0.006 | 0.228 ± 0.006 | 1.11× |
| Aggregate | 5,000 | 1.415 ± 0.032 | 1.407 ± 0.025 | 1.01× |
| Numeric filter | 5,000 | 1.385 ± 0.021 | 2.269 ± 0.033 | 0.61× |
| Text filter | 5,000 | 2.148 ± 0.024 | 3.728 ± 0.010 | 0.58× |
| Group by | 5,000 | 3.344 ± 0.035 | 2.872 ± 0.044 | 1.16× |
| Inner join | 5,000 | 0.330 ± 0.009 | 0.330 ± 0.003 | 1.00× |
| Sort with limit | 5,000 | 1.196 ± 0.013 | 0.715 ± 0.013 | 1.67× |
| Bulk append | 5,000 | 0.203 ± 0.004 | 0.186 ± 0.005 | 1.09× |
| Small commits | 5,000 | 0.052 ± 0.002 | 0.059 ± 0.002 | 0.89× |
| Indexed update commit | 5,000 | 0.158 ± 0.005 | 0.084 ± 0.002 | 1.86× |
| Range delete commit | 5,000 | 0.080 ± 0.001 | 0.063 ± 0.004 | 1.27× |
| Update and delete rollback | 5,000 | 0.047 ± 0.001 | 0.086 ± 0.006 | 0.55× |
| Key hits and misses | 20,000 | 0.439 ± 0.007 | 0.351 ± 0.016 | 1.25× |
| Secondary index | 20,000 | 1.119 ± 0.009 | 0.773 ± 0.055 | 1.45× |
| Primary key ranges | 20,000 | 0.268 ± 0.003 | 0.241 ± 0.007 | 1.11× |
| Aggregate | 20,000 | 5.641 ± 0.145 | 5.897 ± 0.311 | 0.96× |
| Numeric filter | 20,000 | 5.484 ± 0.034 | 9.222 ± 0.089 | 0.59× |
| Text filter | 20,000 | 8.651 ± 0.054 | 15.359 ± 0.256 | 0.56× |
| Group by | 20,000 | 15.468 ± 0.077 | 11.735 ± 0.071 | 1.32× |
| Inner join | 20,000 | 0.340 ± 0.003 | 0.344 ± 0.009 | 0.99× |
| Sort with limit | 20,000 | 4.045 ± 0.076 | 2.042 ± 0.025 | 1.98× |
| Bulk append | 20,000 | 0.305 ± 0.009 | 0.344 ± 0.008 | 0.89× |
| Small commits | 20,000 | 0.067 ± 0.003 | 0.166 ± 0.003 | 0.40× |
| Indexed update commit | 20,000 | 0.192 ± 0.008 | 0.164 ± 0.006 | 1.17× |
| Range delete commit | 20,000 | 0.108 ± 0.004 | 0.191 ± 0.004 | 0.57× |
| Update and delete rollback | 20,000 | 0.055 ± 0.001 | 0.260 ± 0.007 | 0.21× |
| Key hits and misses | 100,000 | 0.470 ± 0.008 | 0.459 ± 0.006 | 1.02× |
| Secondary index | 100,000 | 5.797 ± 0.014 | 8.579 ± 0.247 | 0.68× |
| Primary key ranges | 100,000 | 0.264 ± 0.006 | 0.283 ± 0.009 | 0.93× |
| Aggregate | 100,000 | 27.685 ± 0.509 | 39.699 ± 0.411 | 0.70× |
| Numeric filter | 100,000 | 27.617 ± 0.236 | 48.209 ± 0.963 | 0.57× |
| Text filter | 100,000 | 44.482 ± 0.416 | 89.183 ± 0.478 | 0.50× |
| Group by | 100,000 | 103.053 ± 0.682 | 59.838 ± 1.030 | 1.72× |
| Inner join | 100,000 | 0.326 ± 0.007 | 0.365 ± 0.004 | 0.89× |
| Sort with limit | 100,000 | 19.404 ± 0.364 | 10.621 ± 0.979 | 1.83× |
| Bulk append | 100,000 | 0.701 ± 0.010 | 1.415 ± 0.090 | 0.50× |
| Small commits | 100,000 | 0.065 ± 0.003 | 0.655 ± 0.006 | 0.10× |
| Indexed update commit | 100,000 | 0.238 ± 0.004 | 0.688 ± 0.044 | 0.35× |
| Range delete commit | 100,000 | 0.155 ± 0.007 | 0.959 ± 0.026 | 0.16× |
| Update and delete rollback | 100,000 | 0.065 ± 0.003 | 1.589 ± 0.056 | 0.04× |
