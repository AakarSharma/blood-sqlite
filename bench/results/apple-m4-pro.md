# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fb1f45d9a2fd` with a clean working tree.

## CLI wall time

SQLite CLI 3.51.0 (`96f2e9df7e30`) and Blood SQLite (`69ae6aa057bf`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.765 ± 0.161 | 2.224 ± 0.074 | 1.24× |
| Memory bulk insert | 1,000 | 3.418 ± 0.081 | 2.814 ± 0.017 | 1.21× |
| File bulk create | 1,000 | 3.659 ± 0.077 | 10.651 ± 0.178 | 0.34× |
| File bulk append | 1,000 | 3.418 ± 0.141 | 10.488 ± 0.663 | 0.33× |
| File small commits | 1,000 | 4.858 ± 0.319 | 34.703 ± 0.949 | 0.14× |
| File indexed update commit | 1,000 | 3.513 ± 0.315 | 10.780 ± 0.403 | 0.33× |
| File range delete commit | 1,000 | 3.165 ± 0.131 | 10.335 ± 0.615 | 0.31× |
| File update and delete rollback | 1,000 | 3.595 ± 0.337 | 2.652 ± 0.107 | 1.36× |
| File key hits and misses | 1,000 | 5.406 ± 0.130 | 3.007 ± 0.065 | 1.80× |
| File secondary index | 1,000 | 3.276 ± 0.182 | 2.410 ± 0.061 | 1.36× |
| File primary key ranges | 1,000 | 3.463 ± 0.234 | 2.574 ± 0.024 | 1.35× |
| File aggregate | 1,000 | 3.579 ± 0.208 | 3.025 ± 0.157 | 1.18× |
| File numeric filter | 1,000 | 3.477 ± 0.241 | 2.910 ± 0.045 | 1.19× |
| File text filter | 1,000 | 3.578 ± 0.203 | 3.229 ± 0.151 | 1.11× |
| File group by | 1,000 | 4.261 ± 0.188 | 2.875 ± 0.095 | 1.48× |
| File inner join | 1,000 | 4.164 ± 0.184 | 2.807 ± 0.046 | 1.48× |
| File sort with limit | 1,000 | 3.778 ± 0.075 | 2.748 ± 0.040 | 1.37× |
| File top 3 per team | 1,000 | 3.827 ± 0.204 | 2.871 ± 0.092 | 1.33× |
| File filtered aggregate | 1,000 | 3.551 ± 0.221 | 2.643 ± 0.116 | 1.34× |
| File date bucketing | 1,000 | 3.388 ± 0.219 | 2.701 ± 0.031 | 1.25× |
| File json extraction | 1,000 | 3.452 ± 0.235 | 2.766 ± 0.070 | 1.25× |
| File reopen and key hit | 1,000 | 2.873 ± 0.231 | 2.232 ± 0.054 | 1.29× |
| Memory bulk insert | 5,000 | 6.439 ± 0.163 | 5.880 ± 0.087 | 1.10× |
| File bulk create | 5,000 | 6.440 ± 0.235 | 13.401 ± 0.526 | 0.48× |
| File bulk append | 5,000 | 3.614 ± 0.221 | 11.675 ± 0.660 | 0.31× |
| File small commits | 5,000 | 4.726 ± 0.417 | 34.224 ± 0.909 | 0.14× |
| File indexed update commit | 5,000 | 3.553 ± 0.123 | 11.056 ± 0.310 | 0.32× |
| File range delete commit | 5,000 | 3.775 ± 0.123 | 11.319 ± 0.512 | 0.33× |
| File update and delete rollback | 5,000 | 3.671 ± 0.354 | 3.203 ± 0.063 | 1.15× |
| File key hits and misses | 5,000 | 5.532 ± 0.233 | 2.953 ± 0.103 | 1.87× |
| File secondary index | 5,000 | 3.963 ± 0.132 | 2.933 ± 0.038 | 1.35× |
| File primary key ranges | 5,000 | 4.001 ± 0.162 | 2.807 ± 0.075 | 1.43× |
| File aggregate | 5,000 | 4.903 ± 0.226 | 4.669 ± 0.052 | 1.05× |
| File numeric filter | 5,000 | 4.850 ± 0.281 | 5.343 ± 0.062 | 0.91× |
| File text filter | 5,000 | 5.365 ± 0.237 | 6.866 ± 0.054 | 0.78× |
| File group by | 5,000 | 6.740 ± 0.364 | 4.813 ± 0.171 | 1.40× |
| File inner join | 5,000 | 3.983 ± 0.375 | 2.882 ± 0.076 | 1.38× |
| File sort with limit | 5,000 | 4.810 ± 0.202 | 3.847 ± 0.059 | 1.25× |
| File top 3 per team | 5,000 | 5.924 ± 0.591 | 5.328 ± 0.088 | 1.11× |
| File filtered aggregate | 5,000 | 4.416 ± 0.321 | 3.622 ± 0.091 | 1.22× |
| File date bucketing | 5,000 | 3.789 ± 0.276 | 3.907 ± 0.047 | 0.97× |
| File json extraction | 5,000 | 4.629 ± 0.303 | 4.814 ± 0.073 | 0.96× |
| File reopen and key hit | 5,000 | 3.293 ± 0.257 | 2.443 ± 0.070 | 1.35× |
| Memory bulk insert | 20,000 | 15.733 ± 0.402 | 17.069 ± 0.194 | 0.92× |
| File bulk create | 20,000 | 16.067 ± 0.461 | 25.539 ± 0.675 | 0.63× |
| File bulk append | 20,000 | 6.691 ± 0.521 | 15.978 ± 0.561 | 0.42× |
| File small commits | 20,000 | 5.400 ± 0.505 | 40.139 ± 0.859 | 0.13× |
| File indexed update commit | 20,000 | 4.807 ± 0.117 | 15.738 ± 0.793 | 0.31× |
| File range delete commit | 20,000 | 4.444 ± 0.237 | 15.138 ± 0.385 | 0.29× |
| File update and delete rollback | 20,000 | 4.065 ± 0.543 | 5.766 ± 0.085 | 0.70× |
| File key hits and misses | 20,000 | 5.671 ± 0.218 | 3.131 ± 0.077 | 1.81× |
| File secondary index | 20,000 | 5.447 ± 0.288 | 4.505 ± 0.113 | 1.21× |
| File primary key ranges | 20,000 | 4.681 ± 0.211 | 3.604 ± 0.099 | 1.30× |
| File aggregate | 20,000 | 11.086 ± 0.098 | 13.321 ± 0.279 | 0.83× |
| File numeric filter | 20,000 | 9.775 ± 0.251 | 14.784 ± 0.277 | 0.66× |
| File text filter | 20,000 | 12.839 ± 0.649 | 20.992 ± 0.280 | 0.61× |
| File group by | 20,000 | 20.297 ± 0.230 | 13.385 ± 0.182 | 1.52× |
| File inner join | 20,000 | 3.766 ± 0.261 | 2.990 ± 0.058 | 1.26× |
| File sort with limit | 20,000 | 7.680 ± 0.288 | 7.409 ± 0.124 | 1.04× |
| File top 3 per team | 20,000 | 12.829 ± 0.594 | 16.189 ± 0.402 | 0.79× |
| File filtered aggregate | 20,000 | 7.879 ± 0.367 | 7.403 ± 0.061 | 1.06× |
| File date bucketing | 20,000 | 6.275 ± 0.399 | 8.904 ± 0.058 | 0.70× |
| File json extraction | 20,000 | 8.161 ± 0.401 | 12.183 ± 0.101 | 0.67× |
| File reopen and key hit | 20,000 | 2.849 ± 0.118 | 2.434 ± 0.059 | 1.17× |
| Memory bulk insert | 100,000 | 66.814 ± 0.835 | 80.973 ± 0.230 | 0.83× |
| File bulk create | 100,000 | 67.947 ± 0.588 | 93.268 ± 0.747 | 0.73× |
| File bulk append | 100,000 | 9.498 ± 0.476 | 37.894 ± 0.467 | 0.25× |
| File small commits | 100,000 | 5.784 ± 0.189 | 77.593 ± 0.992 | 0.07× |
| File indexed update commit | 100,000 | 5.704 ± 0.276 | 36.597 ± 0.352 | 0.16× |
| File range delete commit | 100,000 | 5.681 ± 0.081 | 36.748 ± 0.663 | 0.15× |
| File update and delete rollback | 100,000 | 4.675 ± 0.261 | 22.285 ± 0.245 | 0.21× |
| File key hits and misses | 100,000 | 6.205 ± 0.282 | 3.612 ± 0.093 | 1.72× |
| File secondary index | 100,000 | 13.391 ± 0.312 | 13.026 ± 0.278 | 1.03× |
| File primary key ranges | 100,000 | 4.195 ± 0.152 | 3.368 ± 0.020 | 1.25× |
| File aggregate | 100,000 | 35.953 ± 0.558 | 68.944 ± 4.499 | 0.52× |
| File numeric filter | 100,000 | 33.453 ± 0.326 | 70.724 ± 0.791 | 0.47× |
| File text filter | 100,000 | 48.636 ± 0.783 | 113.210 ± 1.458 | 0.43× |
| File group by | 100,000 | 94.508 ± 0.930 | 60.118 ± 0.474 | 1.57× |
| File inner join | 100,000 | 3.972 ± 0.264 | 3.489 ± 0.129 | 1.14× |
| File sort with limit | 100,000 | 23.560 ± 0.137 | 32.447 ± 0.435 | 0.73× |
| File top 3 per team | 100,000 | 51.859 ± 0.493 | 102.746 ± 1.428 | 0.50× |
| File filtered aggregate | 100,000 | 30.547 ± 0.254 | 35.001 ± 0.398 | 0.87× |
| File date bucketing | 100,000 | 20.126 ± 0.187 | 40.506 ± 0.354 | 0.50× |
| File json extraction | 100,000 | 29.090 ± 0.210 | 58.289 ± 0.482 | 0.50× |
| File reopen and key hit | 100,000 | 3.297 ± 0.315 | 2.863 ± 0.056 | 1.15× |

## Steady-state SQL time

SQLite library 3.51.0 (`effafafbeea4`) and Blood SQLite (`69ae6aa057bf`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.415 ± 0.003 | 0.321 ± 0.003 | 1.29× |
| Secondary index | 1,000 | 0.080 ± 0.001 | 0.060 ± 0.002 | 1.33× |
| Primary key ranges | 1,000 | 0.173 ± 0.002 | 0.217 ± 0.002 | 0.80× |
| Aggregate | 1,000 | 0.245 ± 0.003 | 0.304 ± 0.005 | 0.81× |
| Numeric filter | 1,000 | 0.267 ± 0.003 | 0.444 ± 0.008 | 0.60× |
| Text filter | 1,000 | 0.384 ± 0.004 | 0.755 ± 0.015 | 0.51× |
| Group by | 1,000 | 0.596 ± 0.004 | 0.371 ± 0.010 | 1.60× |
| Inner join | 1,000 | 0.241 ± 0.003 | 0.314 ± 0.004 | 0.77× |
| Sort with limit | 1,000 | 0.371 ± 0.004 | 0.287 ± 0.006 | 1.29× |
| Top 3 per team | 1,000 | 0.371 ± 0.004 | 0.384 ± 0.006 | 0.97× |
| Filtered aggregate | 1,000 | 0.188 ± 0.004 | 0.128 ± 0.005 | 1.47× |
| Date bucketing | 1,000 | 0.135 ± 0.003 | 0.180 ± 0.002 | 0.75× |
| JSON extraction | 1,000 | 0.216 ± 0.002 | 0.337 ± 0.004 | 0.64× |
| Bulk append | 1,000 | 0.131 ± 0.004 | 0.140 ± 0.001 | 0.94× |
| Small commits | 1,000 | 0.033 ± 0.002 | 0.031 ± 0.001 | 1.06× |
| Indexed update commit | 1,000 | 0.069 ± 0.002 | 0.042 ± 0.001 | 1.65× |
| Range delete commit | 1,000 | 0.036 ± 0.001 | 0.029 ± 0.002 | 1.25× |
| Update and delete rollback | 1,000 | 0.036 ± 0.002 | 0.049 ± 0.005 | 0.75× |
| Key hits and misses | 5,000 | 0.434 ± 0.008 | 0.345 ± 0.010 | 1.26× |
| Secondary index | 5,000 | 0.241 ± 0.004 | 0.172 ± 0.007 | 1.40× |
| Primary key ranges | 5,000 | 0.180 ± 0.003 | 0.233 ± 0.005 | 0.77× |
| Aggregate | 5,000 | 1.270 ± 0.034 | 1.586 ± 0.018 | 0.80× |
| Numeric filter | 5,000 | 1.329 ± 0.009 | 2.311 ± 0.018 | 0.58× |
| Text filter | 5,000 | 1.917 ± 0.018 | 3.818 ± 0.030 | 0.50× |
| Group by | 5,000 | 3.166 ± 0.044 | 1.641 ± 0.013 | 1.93× |
| Inner join | 5,000 | 0.251 ± 0.007 | 0.332 ± 0.006 | 0.75× |
| Sort with limit | 5,000 | 1.143 ± 0.009 | 0.731 ± 0.012 | 1.56× |
| Top 3 per team | 5,000 | 1.861 ± 0.035 | 2.065 ± 0.018 | 0.90× |
| Filtered aggregate | 5,000 | 0.918 ± 0.005 | 0.527 ± 0.002 | 1.74× |
| Date bucketing | 5,000 | 0.638 ± 0.015 | 0.890 ± 0.005 | 0.72× |
| JSON extraction | 5,000 | 1.068 ± 0.011 | 1.721 ± 0.025 | 0.62× |
| Bulk append | 5,000 | 0.171 ± 0.004 | 0.189 ± 0.005 | 0.90× |
| Small commits | 5,000 | 0.045 ± 0.002 | 0.068 ± 0.003 | 0.67× |
| Indexed update commit | 5,000 | 0.141 ± 0.005 | 0.088 ± 0.004 | 1.61× |
| Range delete commit | 5,000 | 0.066 ± 0.003 | 0.065 ± 0.002 | 1.02× |
| Update and delete rollback | 5,000 | 0.040 ± 0.002 | 0.083 ± 0.004 | 0.48× |
| Key hits and misses | 20,000 | 0.467 ± 0.005 | 0.373 ± 0.008 | 1.25× |
| Secondary index | 20,000 | 0.972 ± 0.004 | 0.754 ± 0.032 | 1.29× |
| Primary key ranges | 20,000 | 0.202 ± 0.006 | 0.244 ± 0.004 | 0.82× |
| Aggregate | 20,000 | 5.064 ± 0.074 | 6.338 ± 0.027 | 0.80× |
| Numeric filter | 20,000 | 5.248 ± 0.029 | 9.200 ± 0.049 | 0.57× |
| Text filter | 20,000 | 7.735 ± 0.067 | 15.335 ± 0.047 | 0.50× |
| Group by | 20,000 | 14.755 ± 0.071 | 6.818 ± 0.174 | 2.16× |
| Inner join | 20,000 | 0.272 ± 0.009 | 0.357 ± 0.009 | 0.76× |
| Sort with limit | 20,000 | 3.866 ± 0.015 | 2.181 ± 0.048 | 1.77× |
| Top 3 per team | 20,000 | 7.718 ± 0.062 | 9.236 ± 0.108 | 0.84× |
| Filtered aggregate | 20,000 | 4.205 ± 0.017 | 2.195 ± 0.035 | 1.92× |
| Date bucketing | 20,000 | 2.652 ± 0.043 | 3.614 ± 0.053 | 0.73× |
| JSON extraction | 20,000 | 4.416 ± 0.044 | 6.973 ± 0.012 | 0.63× |
| Bulk append | 20,000 | 0.263 ± 0.008 | 0.312 ± 0.004 | 0.84× |
| Small commits | 20,000 | 0.066 ± 0.006 | 0.209 ± 0.008 | 0.31× |
| Indexed update commit | 20,000 | 0.167 ± 0.004 | 0.152 ± 0.009 | 1.10× |
| Range delete commit | 20,000 | 0.110 ± 0.006 | 0.189 ± 0.006 | 0.58× |
| Update and delete rollback | 20,000 | 0.050 ± 0.003 | 0.254 ± 0.004 | 0.19× |
| Key hits and misses | 100,000 | 0.491 ± 0.005 | 0.480 ± 0.007 | 1.02× |
| Secondary index | 100,000 | 5.199 ± 0.020 | 8.392 ± 0.725 | 0.62× |
| Primary key ranges | 100,000 | 0.211 ± 0.005 | 0.292 ± 0.007 | 0.72× |
| Aggregate | 100,000 | 25.734 ± 0.333 | 40.968 ± 1.403 | 0.63× |
| Numeric filter | 100,000 | 26.841 ± 0.193 | 46.590 ± 0.473 | 0.58× |
| Text filter | 100,000 | 38.725 ± 0.146 | 92.497 ± 2.343 | 0.42× |
| Group by | 100,000 | 85.832 ± 0.713 | 36.693 ± 0.753 | 2.34× |
| Inner join | 100,000 | 0.271 ± 0.006 | 0.372 ± 0.002 | 0.73× |
| Sort with limit | 100,000 | 18.105 ± 0.148 | 10.493 ± 0.567 | 1.73× |
| Top 3 per team | 100,000 | 42.566 ± 0.224 | 80.491 ± 1.683 | 0.53× |
| Filtered aggregate | 100,000 | 24.331 ± 0.141 | 11.603 ± 0.160 | 2.10× |
| Date bucketing | 100,000 | 13.784 ± 0.096 | 18.699 ± 0.280 | 0.74× |
| JSON extraction | 100,000 | 21.748 ± 0.184 | 34.963 ± 0.294 | 0.62× |
| Bulk append | 100,000 | 0.632 ± 0.013 | 1.121 ± 0.016 | 0.56× |
| Small commits | 100,000 | 0.067 ± 0.004 | 0.855 ± 0.004 | 0.08× |
| Indexed update commit | 100,000 | 0.222 ± 0.009 | 0.532 ± 0.010 | 0.42× |
| Range delete commit | 100,000 | 0.145 ± 0.003 | 0.873 ± 0.010 | 0.17× |
| Update and delete rollback | 100,000 | 0.059 ± 0.004 | 1.385 ± 0.015 | 0.04× |
