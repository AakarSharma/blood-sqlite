# Blood performance across revisions

Earlier build `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current build `d6acbda205e1489e8417c089d5a8c1301fb5a38f`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 76 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 1.949 | 2.053 | 0.95× | 2.406 | 2.468 | 10/10 |
| Memory bulk insert | 1,000 | 3.639 | 2.288 | 1.59× | 4.393 | 3.119 | 10/10 |
| File bulk create | 1,000 | 11.284 | 10.143 | 1.11× | 4.272 | 3.613 | 0/10 |
| File bulk append | 1,000 | 11.190 | 11.033 | 1.01× | 3.908 | 3.725 | 0/10 |
| File small commits | 1,000 | 33.079 | 33.401 | 0.99× | 4.558 | 4.350 | 0/10 |
| File indexed update commit | 1,000 | 10.244 | 10.320 | 0.99× | 3.257 | 3.188 | 0/10 |
| File range delete commit | 1,000 | 10.392 | 10.411 | 1.00× | 3.287 | 3.142 | 0/10 |
| File update and delete rollback | 1,000 | 2.460 | 2.312 | 1.06× | 2.938 | 2.969 | 10/10 |
| File key hits and misses | 1,000 | 2.703 | 2.788 | 0.97× | 4.532 | 4.639 | 10/10 |
| File secondary index | 1,000 | 2.284 | 2.369 | 0.96× | 2.940 | 3.048 | 10/10 |
| File primary key ranges | 1,000 | 2.434 | 2.447 | 0.99× | 3.307 | 3.340 | 10/10 |
| File aggregate | 1,000 | 2.610 | 2.427 | 1.08× | 2.998 | 3.185 | 10/10 |
| File numeric filter | 1,000 | 2.824 | 2.355 | 1.20× | 3.266 | 3.133 | 10/10 |
| File text filter | 1,000 | 3.146 | 2.342 | 1.34× | 3.294 | 3.241 | 10/10 |
| File group by | 1,000 | 2.701 | 2.417 | 1.12× | 3.428 | 3.454 | 10/10 |
| File inner join | 1,000 | 2.599 | 2.538 | 1.02× | 3.447 | 3.493 | 10/10 |
| File sort with limit | 1,000 | 2.598 | 2.344 | 1.11× | 3.176 | 3.178 | 10/10 |
| File top 3 per team | 1,000 | 2.690 | 2.373 | 1.13× | 3.114 | 3.193 | 10/10 |
| File filtered aggregate | 1,000 | 2.453 | 2.321 | 1.06× | 2.911 | 2.966 | 10/10 |
| File date bucketing | 1,000 | 2.504 | 2.300 | 1.09× | 2.819 | 3.010 | 10/10 |
| File json extraction | 1,000 | 2.697 | 2.303 | 1.17× | 2.973 | 2.985 | 10/10 |
| File reopen and key hit | 1,000 | 2.103 | 2.279 | 0.92× | 2.731 | 2.791 | 10/10 |
| Memory bulk insert | 5,000 | 5.531 | 3.535 | 1.56× | 5.440 | 5.432 | 10/10 |
| File bulk create | 5,000 | 13.822 | 11.847 | 1.17× | 5.890 | 5.853 | 0/10 |
| File bulk append | 5,000 | 11.387 | 9.809 | 1.16× | 3.517 | 3.601 | 0/10 |
| File small commits | 5,000 | 33.934 | 32.810 | 1.03× | 4.496 | 4.362 | 0/10 |
| File indexed update commit | 5,000 | 10.848 | 10.221 | 1.06× | 3.302 | 3.442 | 0/10 |
| File range delete commit | 5,000 | 11.292 | 10.260 | 1.10× | 3.337 | 3.337 | 0/10 |
| File update and delete rollback | 5,000 | 3.038 | 2.547 | 1.19× | 3.056 | 3.064 | 10/10 |
| File key hits and misses | 5,000 | 2.787 | 2.756 | 1.01× | 4.616 | 4.715 | 10/10 |
| File secondary index | 5,000 | 2.691 | 2.545 | 1.06× | 3.313 | 3.345 | 10/10 |
| File primary key ranges | 5,000 | 2.781 | 2.538 | 1.10× | 3.465 | 3.360 | 10/10 |
| File aggregate | 5,000 | 4.476 | 2.430 | 1.84× | 4.264 | 4.119 | 10/10 |
| File numeric filter | 5,000 | 5.282 | 2.628 | 2.01× | 4.176 | 4.102 | 10/10 |
| File text filter | 5,000 | 6.657 | 2.799 | 2.38× | 4.985 | 4.905 | 10/10 |
| File group by | 5,000 | 4.662 | 2.661 | 1.75× | 6.169 | 6.149 | 10/10 |
| File inner join | 5,000 | 2.725 | 2.518 | 1.08× | 3.461 | 3.462 | 10/10 |
| File sort with limit | 5,000 | 3.550 | 2.719 | 1.31× | 4.013 | 4.193 | 10/10 |
| File top 3 per team | 5,000 | 5.020 | 2.572 | 1.95× | 4.797 | 4.771 | 10/10 |
| File filtered aggregate | 5,000 | 3.379 | 2.590 | 1.30× | 3.802 | 3.822 | 10/10 |
| File date bucketing | 5,000 | 3.733 | 2.517 | 1.48× | 3.474 | 3.568 | 10/10 |
| File json extraction | 5,000 | 4.573 | 2.487 | 1.84× | 3.850 | 3.834 | 10/10 |
| File reopen and key hit | 5,000 | 2.123 | 2.215 | 0.96× | 2.642 | 2.725 | 10/10 |
| Memory bulk insert | 20,000 | 16.754 | 7.807 | 2.15× | 14.770 | 14.483 | 10/10 |
| File bulk create | 20,000 | 24.860 | 17.338 | 1.43× | 14.931 | 15.597 | 0/10 |
| File bulk append | 20,000 | 14.595 | 12.036 | 1.21× | 4.216 | 5.153 | 0/10 |
| File small commits | 20,000 | 39.392 | 33.861 | 1.16× | 4.506 | 4.945 | 0/10 |
| File indexed update commit | 20,000 | 14.944 | 11.016 | 1.36× | 3.852 | 3.745 | 0/10 |
| File range delete commit | 20,000 | 14.944 | 11.417 | 1.31× | 3.970 | 3.721 | 0/10 |
| File update and delete rollback | 20,000 | 5.700 | 3.223 | 1.77× | 3.877 | 3.446 | 10/10 |
| File key hits and misses | 20,000 | 2.990 | 2.865 | 1.04× | 4.825 | 4.975 | 10/10 |
| File secondary index | 20,000 | 4.263 | 3.562 | 1.20× | 4.729 | 4.633 | 10/10 |
| File primary key ranges | 20,000 | 2.993 | 2.713 | 1.10× | 3.642 | 3.564 | 10/10 |
| File aggregate | 20,000 | 11.499 | 3.277 | 3.51× | 8.905 | 8.696 | 10/10 |
| File numeric filter | 20,000 | 14.478 | 3.945 | 3.67× | 8.599 | 8.706 | 10/10 |
| File text filter | 20,000 | 20.560 | 4.364 | 4.71× | 11.231 | 11.150 | 10/10 |
| File group by | 20,000 | 11.689 | 3.802 | 3.07× | 18.300 | 18.042 | 10/10 |
| File inner join | 20,000 | 2.854 | 2.648 | 1.08× | 3.470 | 3.542 | 10/10 |
| File sort with limit | 20,000 | 7.192 | 3.458 | 2.08× | 6.893 | 6.906 | 10/10 |
| File top 3 per team | 20,000 | 15.750 | 3.197 | 4.93× | 11.957 | 11.189 | 10/10 |
| File filtered aggregate | 20,000 | 7.346 | 3.233 | 2.27× | 7.555 | 7.268 | 10/10 |
| File date bucketing | 20,000 | 8.785 | 3.103 | 2.83× | 5.966 | 5.855 | 10/10 |
| File json extraction | 20,000 | 12.474 | 3.671 | 3.40× | 7.966 | 7.607 | 10/10 |
| File reopen and key hit | 20,000 | 2.392 | 2.324 | 1.03× | 2.940 | 2.829 | 10/10 |
| Memory bulk insert | 100,000 | 80.510 | 31.547 | 2.55× | 67.693 | 67.243 | 10/10 |
| File bulk create | 100,000 | 92.622 | 44.642 | 2.07× | 68.375 | 67.903 | 10/10 |
| File bulk append | 100,000 | 39.154 | 17.192 | 2.28× | 7.554 | 7.487 | 0/10 |
| File small commits | 100,000 | 79.633 | 45.361 | 1.76× | 5.228 | 5.164 | 0/10 |
| File indexed update commit | 100,000 | 36.866 | 20.149 | 1.83× | 5.310 | 5.190 | 0/10 |
| File range delete commit | 100,000 | 37.605 | 20.377 | 1.85× | 5.175 | 5.183 | 0/10 |
| File update and delete rollback | 100,000 | 23.049 | 6.902 | 3.34× | 4.267 | 4.230 | 0/10 |
| File key hits and misses | 100,000 | 3.467 | 3.163 | 1.10× | 5.278 | 5.202 | 10/10 |
| File secondary index | 100,000 | 13.362 | 9.043 | 1.48× | 19.400 | 18.619 | 10/10 |
| File primary key ranges | 100,000 | 4.385 | 2.934 | 1.49× | 4.963 | 3.703 | 10/10 |
| File aggregate | 100,000 | 63.272 | 6.905 | 9.16× | 34.959 | 33.237 | 10/10 |
| File numeric filter | 100,000 | 69.756 | 10.249 | 6.81× | 34.308 | 33.736 | 10/10 |
| File text filter | 100,000 | 111.989 | 13.015 | 8.60× | 48.137 | 47.638 | 10/10 |
| File group by | 100,000 | 58.646 | 10.505 | 5.58× | 108.339 | 106.867 | 10/10 |
| File inner join | 100,000 | 3.268 | 2.838 | 1.15× | 3.899 | 3.753 | 10/10 |
| File sort with limit | 100,000 | 31.892 | 8.029 | 3.97× | 24.538 | 24.552 | 10/10 |
| File top 3 per team | 100,000 | 104.296 | 7.584 | 13.75× | 53.836 | 53.379 | 10/10 |
| File filtered aggregate | 100,000 | 35.130 | 7.420 | 4.73× | 32.960 | 32.394 | 10/10 |
| File date bucketing | 100,000 | 40.890 | 6.749 | 6.06× | 22.329 | 21.847 | 10/10 |
| File json extraction | 100,000 | 58.824 | 9.057 | 6.50× | 27.715 | 27.338 | 10/10 |
| File reopen and key hit | 100,000 | 2.857 | 2.532 | 1.13× | 3.123 | 3.083 | 10/10 |

## In-memory SQL time

Blood's median fell in 72 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.302 | 0.286 | 1.06× | 0.387 | 0.383 | 10/10 |
| Secondary index | 1,000 | 0.057 | 0.049 | 1.18× | 0.086 | 0.086 | 10/10 |
| Primary key ranges | 1,000 | 0.218 | 0.113 | 1.94× | 0.237 | 0.236 | 10/10 |
| Aggregate | 1,000 | 0.308 | 0.036 | 8.48× | 0.282 | 0.274 | 10/10 |
| Numeric filter | 1,000 | 0.441 | 0.060 | 7.31× | 0.275 | 0.274 | 10/10 |
| Text filter | 1,000 | 0.748 | 0.086 | 8.73× | 0.428 | 0.431 | 10/10 |
| Group by | 1,000 | 0.363 | 0.118 | 3.07× | 0.646 | 0.639 | 10/10 |
| Inner join | 1,000 | 0.343 | 0.135 | 2.55× | 0.304 | 0.301 | 10/10 |
| Sort with limit | 1,000 | 0.286 | 0.092 | 3.12× | 0.365 | 0.367 | 10/10 |
| Top 3 per team | 1,000 | 0.375 | 0.057 | 6.54× | 0.404 | 0.402 | 10/10 |
| Filtered aggregate | 1,000 | 0.123 | 0.046 | 2.71× | 0.203 | 0.201 | 10/10 |
| Date bucketing | 1,000 | 0.179 | 0.028 | 6.47× | 0.143 | 0.143 | 10/10 |
| JSON extraction | 1,000 | 0.334 | 0.032 | 10.40× | 0.228 | 0.232 | 10/10 |
| Bulk append | 1,000 | 0.141 | 0.053 | 2.64× | 0.150 | 0.150 | 10/10 |
| Small commits | 1,000 | 0.030 | 0.028 | 1.09× | 0.038 | 0.037 | 10/10 |
| Indexed update commit | 1,000 | 0.040 | 0.032 | 1.27× | 0.072 | 0.072 | 10/10 |
| Range delete commit | 1,000 | 0.028 | 0.021 | 1.34× | 0.038 | 0.039 | 10/10 |
| Update and delete rollback | 1,000 | 0.042 | 0.028 | 1.53× | 0.038 | 0.037 | 10/10 |
| Key hits and misses | 5,000 | 0.323 | 0.282 | 1.14× | 0.412 | 0.413 | 10/10 |
| Secondary index | 5,000 | 0.168 | 0.081 | 2.07× | 0.287 | 0.283 | 10/10 |
| Primary key ranges | 5,000 | 0.233 | 0.113 | 2.07× | 0.259 | 0.242 | 10/10 |
| Aggregate | 5,000 | 1.558 | 0.090 | 17.35× | 1.393 | 1.377 | 10/10 |
| Numeric filter | 5,000 | 2.244 | 0.174 | 12.93× | 1.354 | 1.351 | 10/10 |
| Text filter | 5,000 | 3.792 | 0.293 | 12.92× | 2.122 | 2.102 | 10/10 |
| Group by | 5,000 | 1.680 | 0.313 | 5.38× | 3.325 | 3.291 | 10/10 |
| Inner join | 5,000 | 0.359 | 0.138 | 2.60× | 0.317 | 0.328 | 10/10 |
| Sort with limit | 5,000 | 0.734 | 0.160 | 4.58× | 1.206 | 1.181 | 10/10 |
| Top 3 per team | 5,000 | 2.048 | 0.115 | 17.88× | 2.062 | 2.051 | 10/10 |
| Filtered aggregate | 5,000 | 0.526 | 0.098 | 5.36× | 0.983 | 0.974 | 10/10 |
| Date bucketing | 5,000 | 0.889 | 0.067 | 13.34× | 0.702 | 0.698 | 10/10 |
| JSON extraction | 5,000 | 1.711 | 0.105 | 16.24× | 1.170 | 1.155 | 10/10 |
| Bulk append | 5,000 | 0.177 | 0.047 | 3.74× | 0.186 | 0.189 | 10/10 |
| Small commits | 5,000 | 0.066 | 0.029 | 2.24× | 0.048 | 0.048 | 10/10 |
| Indexed update commit | 5,000 | 0.081 | 0.050 | 1.63× | 0.145 | 0.147 | 10/10 |
| Range delete commit | 5,000 | 0.062 | 0.027 | 2.30× | 0.080 | 0.072 | 10/10 |
| Update and delete rollback | 5,000 | 0.079 | 0.029 | 2.73× | 0.044 | 0.041 | 10/10 |
| Key hits and misses | 20,000 | 0.350 | 0.294 | 1.19× | 0.428 | 0.428 | 10/10 |
| Secondary index | 20,000 | 0.698 | 0.241 | 2.90× | 1.091 | 1.083 | 10/10 |
| Primary key ranges | 20,000 | 0.239 | 0.115 | 2.08× | 0.261 | 0.260 | 10/10 |
| Aggregate | 20,000 | 6.337 | 0.337 | 18.79× | 5.554 | 5.502 | 10/10 |
| Numeric filter | 20,000 | 9.123 | 0.648 | 14.08× | 5.434 | 5.416 | 10/10 |
| Text filter | 20,000 | 15.318 | 1.169 | 13.10× | 8.422 | 8.520 | 10/10 |
| Group by | 20,000 | 6.683 | 1.112 | 6.01× | 15.197 | 15.064 | 10/10 |
| Inner join | 20,000 | 0.370 | 0.135 | 2.74× | 0.330 | 0.330 | 10/10 |
| Sort with limit | 20,000 | 2.157 | 0.376 | 5.74× | 4.033 | 3.958 | 10/10 |
| Top 3 per team | 20,000 | 9.504 | 0.361 | 26.30× | 8.498 | 8.527 | 10/10 |
| Filtered aggregate | 20,000 | 2.173 | 0.336 | 6.48× | 4.423 | 4.418 | 10/10 |
| Date bucketing | 20,000 | 3.594 | 0.218 | 16.49× | 2.885 | 2.858 | 10/10 |
| JSON extraction | 20,000 | 6.948 | 0.398 | 17.45× | 4.713 | 4.706 | 10/10 |
| Bulk append | 20,000 | 0.313 | 0.051 | 6.18× | 0.294 | 0.292 | 10/10 |
| Small commits | 20,000 | 0.204 | 0.032 | 6.37× | 0.062 | 0.060 | 10/10 |
| Indexed update commit | 20,000 | 0.148 | 0.067 | 2.22× | 0.181 | 0.179 | 10/10 |
| Range delete commit | 20,000 | 0.182 | 0.047 | 3.85× | 0.107 | 0.104 | 10/10 |
| Update and delete rollback | 20,000 | 0.254 | 0.037 | 6.89× | 0.054 | 0.054 | 10/10 |
| Key hits and misses | 100,000 | 0.466 | 0.340 | 1.37× | 0.424 | 0.425 | 10/10 |
| Secondary index | 100,000 | 7.479 | 2.299 | 3.25× | 5.644 | 5.683 | 10/10 |
| Primary key ranges | 100,000 | 0.284 | 0.140 | 2.03× | 0.252 | 0.257 | 10/10 |
| Aggregate | 100,000 | 40.343 | 4.300 | 9.38× | 28.386 | 28.062 | 10/10 |
| Numeric filter | 100,000 | 47.737 | 5.673 | 8.42× | 27.951 | 27.643 | 10/10 |
| Text filter | 100,000 | 94.004 | 11.003 | 8.54× | 43.635 | 43.386 | 10/10 |
| Group by | 100,000 | 36.814 | 10.408 | 3.54× | 102.479 | 100.826 | 10/10 |
| Inner join | 100,000 | 0.404 | 0.151 | 2.68× | 0.325 | 0.315 | 10/10 |
| Sort with limit | 100,000 | 12.594 | 2.994 | 4.21× | 19.003 | 18.878 | 10/10 |
| Top 3 per team | 100,000 | 81.404 | 2.967 | 27.44× | 50.271 | 50.492 | 10/10 |
| Filtered aggregate | 100,000 | 11.566 | 3.373 | 3.43× | 28.397 | 28.177 | 10/10 |
| Date bucketing | 100,000 | 18.529 | 1.791 | 10.34× | 17.941 | 17.596 | 10/10 |
| JSON extraction | 100,000 | 35.371 | 2.410 | 14.68× | 23.860 | 23.384 | 10/10 |
| Bulk append | 100,000 | 1.134 | 0.383 | 2.96× | 0.701 | 0.698 | 9/10 |
| Small commits | 100,000 | 0.866 | 0.048 | 17.90× | 0.060 | 0.059 | 10/10 |
| Indexed update commit | 100,000 | 0.540 | 0.099 | 5.46× | 0.222 | 0.224 | 10/10 |
| Range delete commit | 100,000 | 1.352 | 0.137 | 9.88× | 0.170 | 0.146 | 8/10 |
| Update and delete rollback | 100,000 | 1.433 | 0.051 | 28.01× | 0.064 | 0.060 | 9/10 |
