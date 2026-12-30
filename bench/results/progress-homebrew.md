# Blood performance across revisions

Earlier build `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current build `fe9dd531e307a5f5037c07a9616a318600ce4358`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 78 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 1.949 | 2.060 | 0.95× | 2.406 | 2.549 | 10/10 |
| Memory bulk insert | 1,000 | 3.639 | 2.320 | 1.57× | 4.393 | 3.258 | 10/10 |
| File bulk create | 1,000 | 11.284 | 10.591 | 1.07× | 4.272 | 3.692 | 0/10 |
| File bulk append | 1,000 | 11.190 | 10.433 | 1.07× | 3.908 | 3.407 | 0/10 |
| File small commits | 1,000 | 33.079 | 33.175 | 1.00× | 4.558 | 4.523 | 0/10 |
| File indexed update commit | 1,000 | 10.244 | 10.368 | 0.99× | 3.257 | 3.282 | 0/10 |
| File range delete commit | 1,000 | 10.392 | 10.247 | 1.01× | 3.287 | 3.208 | 0/10 |
| File update and delete rollback | 1,000 | 2.460 | 2.322 | 1.06× | 2.938 | 3.022 | 10/10 |
| File key hits and misses | 1,000 | 2.703 | 2.664 | 1.01× | 4.532 | 4.609 | 10/10 |
| File secondary index | 1,000 | 2.284 | 2.305 | 0.99× | 2.940 | 3.013 | 10/10 |
| File primary key ranges | 1,000 | 2.434 | 2.302 | 1.06× | 3.307 | 3.313 | 10/10 |
| File aggregate | 1,000 | 2.610 | 2.308 | 1.13× | 2.998 | 3.041 | 10/10 |
| File numeric filter | 1,000 | 2.824 | 2.308 | 1.22× | 3.266 | 3.069 | 10/10 |
| File text filter | 1,000 | 3.146 | 2.349 | 1.34× | 3.294 | 3.236 | 10/10 |
| File group by | 1,000 | 2.701 | 2.357 | 1.15× | 3.428 | 3.484 | 10/10 |
| File inner join | 1,000 | 2.599 | 2.277 | 1.14× | 3.447 | 3.421 | 10/10 |
| File sort with limit | 1,000 | 2.598 | 2.353 | 1.10× | 3.176 | 3.147 | 10/10 |
| File top 3 per team | 1,000 | 2.690 | 2.306 | 1.17× | 3.114 | 3.193 | 10/10 |
| File filtered aggregate | 1,000 | 2.453 | 2.317 | 1.06× | 2.911 | 2.989 | 10/10 |
| File date bucketing | 1,000 | 2.504 | 2.268 | 1.10× | 2.819 | 2.913 | 10/10 |
| File json extraction | 1,000 | 2.697 | 2.233 | 1.21× | 2.973 | 2.945 | 10/10 |
| File reopen and key hit | 1,000 | 2.103 | 2.190 | 0.96× | 2.731 | 2.719 | 10/10 |
| Memory bulk insert | 5,000 | 5.531 | 3.454 | 1.60× | 5.440 | 5.477 | 10/10 |
| File bulk create | 5,000 | 13.822 | 11.486 | 1.20× | 5.890 | 5.825 | 0/10 |
| File bulk append | 5,000 | 11.387 | 10.799 | 1.05× | 3.517 | 3.629 | 0/10 |
| File small commits | 5,000 | 33.934 | 32.205 | 1.05× | 4.496 | 4.396 | 0/10 |
| File indexed update commit | 5,000 | 10.848 | 10.851 | 1.00× | 3.302 | 3.421 | 0/10 |
| File range delete commit | 5,000 | 11.292 | 9.673 | 1.17× | 3.337 | 3.250 | 0/10 |
| File update and delete rollback | 5,000 | 3.038 | 2.512 | 1.21× | 3.056 | 3.142 | 10/10 |
| File key hits and misses | 5,000 | 2.787 | 2.710 | 1.03× | 4.616 | 4.724 | 10/10 |
| File secondary index | 5,000 | 2.691 | 2.475 | 1.09× | 3.313 | 3.379 | 10/10 |
| File primary key ranges | 5,000 | 2.781 | 2.417 | 1.15× | 3.465 | 3.399 | 10/10 |
| File aggregate | 5,000 | 4.476 | 2.407 | 1.86× | 4.264 | 4.231 | 10/10 |
| File numeric filter | 5,000 | 5.282 | 2.610 | 2.02× | 4.176 | 4.177 | 10/10 |
| File text filter | 5,000 | 6.657 | 2.781 | 2.39× | 4.985 | 4.860 | 10/10 |
| File group by | 5,000 | 4.662 | 2.637 | 1.77× | 6.169 | 6.127 | 10/10 |
| File inner join | 5,000 | 2.725 | 2.405 | 1.13× | 3.461 | 3.455 | 10/10 |
| File sort with limit | 5,000 | 3.550 | 2.585 | 1.37× | 4.013 | 4.022 | 10/10 |
| File top 3 per team | 5,000 | 5.020 | 2.535 | 1.98× | 4.797 | 4.834 | 10/10 |
| File filtered aggregate | 5,000 | 3.379 | 2.474 | 1.37× | 3.802 | 3.780 | 10/10 |
| File date bucketing | 5,000 | 3.733 | 2.522 | 1.48× | 3.474 | 3.527 | 10/10 |
| File json extraction | 5,000 | 4.573 | 2.571 | 1.78× | 3.850 | 3.925 | 10/10 |
| File reopen and key hit | 5,000 | 2.123 | 2.219 | 0.96× | 2.642 | 2.773 | 10/10 |
| Memory bulk insert | 20,000 | 16.754 | 7.937 | 2.11× | 14.770 | 14.603 | 10/10 |
| File bulk create | 20,000 | 24.860 | 16.174 | 1.54× | 14.931 | 14.863 | 1/10 |
| File bulk append | 20,000 | 14.595 | 11.160 | 1.31× | 4.216 | 4.192 | 0/10 |
| File small commits | 20,000 | 39.392 | 34.249 | 1.15× | 4.506 | 4.741 | 0/10 |
| File indexed update commit | 20,000 | 14.944 | 11.506 | 1.30× | 3.852 | 3.793 | 0/10 |
| File range delete commit | 20,000 | 14.944 | 10.578 | 1.41× | 3.970 | 3.704 | 0/10 |
| File update and delete rollback | 20,000 | 5.700 | 2.969 | 1.92× | 3.877 | 3.320 | 10/10 |
| File key hits and misses | 20,000 | 2.990 | 2.947 | 1.01× | 4.825 | 5.240 | 10/10 |
| File secondary index | 20,000 | 4.263 | 2.993 | 1.42× | 4.729 | 4.734 | 10/10 |
| File primary key ranges | 20,000 | 2.993 | 2.578 | 1.16× | 3.642 | 3.592 | 10/10 |
| File aggregate | 20,000 | 11.499 | 3.047 | 3.77× | 8.905 | 8.715 | 10/10 |
| File numeric filter | 20,000 | 14.478 | 4.023 | 3.60× | 8.599 | 8.806 | 10/10 |
| File text filter | 20,000 | 20.560 | 4.324 | 4.76× | 11.231 | 11.372 | 10/10 |
| File group by | 20,000 | 11.689 | 3.652 | 3.20× | 18.300 | 18.182 | 10/10 |
| File inner join | 20,000 | 2.854 | 2.503 | 1.14× | 3.470 | 3.616 | 10/10 |
| File sort with limit | 20,000 | 7.192 | 3.396 | 2.12× | 6.893 | 7.006 | 10/10 |
| File top 3 per team | 20,000 | 15.750 | 3.207 | 4.91× | 11.957 | 11.286 | 10/10 |
| File filtered aggregate | 20,000 | 7.346 | 3.177 | 2.31× | 7.555 | 7.387 | 10/10 |
| File date bucketing | 20,000 | 8.785 | 2.980 | 2.95× | 5.966 | 5.887 | 10/10 |
| File json extraction | 20,000 | 12.474 | 3.457 | 3.61× | 7.966 | 7.660 | 10/10 |
| File reopen and key hit | 20,000 | 2.392 | 2.283 | 1.05× | 2.940 | 2.883 | 10/10 |
| Memory bulk insert | 100,000 | 80.510 | 32.440 | 2.48× | 67.693 | 69.423 | 10/10 |
| File bulk create | 100,000 | 92.622 | 44.109 | 2.10× | 68.375 | 68.791 | 10/10 |
| File bulk append | 100,000 | 39.154 | 16.395 | 2.39× | 7.554 | 7.543 | 0/10 |
| File small commits | 100,000 | 79.633 | 41.796 | 1.91× | 5.228 | 5.162 | 0/10 |
| File indexed update commit | 100,000 | 36.866 | 15.868 | 2.32× | 5.310 | 5.134 | 0/10 |
| File range delete commit | 100,000 | 37.605 | 16.131 | 2.33× | 5.175 | 5.046 | 0/10 |
| File update and delete rollback | 100,000 | 23.049 | 5.544 | 4.16× | 4.267 | 4.155 | 0/10 |
| File key hits and misses | 100,000 | 3.467 | 3.037 | 1.14× | 5.278 | 5.193 | 10/10 |
| File secondary index | 100,000 | 13.362 | 5.302 | 2.52× | 19.400 | 18.560 | 10/10 |
| File primary key ranges | 100,000 | 4.385 | 2.687 | 1.63× | 4.963 | 3.724 | 10/10 |
| File aggregate | 100,000 | 63.272 | 5.793 | 10.92× | 34.959 | 33.579 | 10/10 |
| File numeric filter | 100,000 | 69.756 | 9.357 | 7.45× | 34.308 | 33.973 | 10/10 |
| File text filter | 100,000 | 111.989 | 12.187 | 9.19× | 48.137 | 48.794 | 10/10 |
| File group by | 100,000 | 58.646 | 9.640 | 6.08× | 108.339 | 109.006 | 10/10 |
| File inner join | 100,000 | 3.268 | 2.706 | 1.21× | 3.899 | 3.828 | 10/10 |
| File sort with limit | 100,000 | 31.892 | 7.574 | 4.21× | 24.538 | 23.931 | 10/10 |
| File top 3 per team | 100,000 | 104.296 | 6.519 | 16.00× | 53.836 | 54.163 | 10/10 |
| File filtered aggregate | 100,000 | 35.130 | 6.569 | 5.35× | 32.960 | 32.933 | 10/10 |
| File date bucketing | 100,000 | 40.890 | 5.876 | 6.96× | 22.329 | 21.779 | 10/10 |
| File json extraction | 100,000 | 58.824 | 8.558 | 6.87× | 27.715 | 27.179 | 10/10 |
| File reopen and key hit | 100,000 | 2.857 | 2.513 | 1.14× | 3.123 | 3.061 | 9/10 |

## In-memory SQL time

Blood's median fell in 72 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.302 | 0.263 | 1.15× | 0.387 | 0.384 | 10/10 |
| Secondary index | 1,000 | 0.057 | 0.049 | 1.18× | 0.086 | 0.086 | 10/10 |
| Primary key ranges | 1,000 | 0.218 | 0.115 | 1.90× | 0.237 | 0.238 | 10/10 |
| Aggregate | 1,000 | 0.308 | 0.038 | 8.19× | 0.282 | 0.278 | 10/10 |
| Numeric filter | 1,000 | 0.441 | 0.061 | 7.21× | 0.275 | 0.276 | 10/10 |
| Text filter | 1,000 | 0.748 | 0.085 | 8.84× | 0.428 | 0.428 | 10/10 |
| Group by | 1,000 | 0.363 | 0.117 | 3.11× | 0.646 | 0.647 | 10/10 |
| Inner join | 1,000 | 0.343 | 0.135 | 2.54× | 0.304 | 0.305 | 10/10 |
| Sort with limit | 1,000 | 0.286 | 0.091 | 3.14× | 0.365 | 0.367 | 10/10 |
| Top 3 per team | 1,000 | 0.375 | 0.060 | 6.25× | 0.404 | 0.403 | 10/10 |
| Filtered aggregate | 1,000 | 0.123 | 0.046 | 2.67× | 0.203 | 0.202 | 10/10 |
| Date bucketing | 1,000 | 0.179 | 0.027 | 6.65× | 0.143 | 0.142 | 10/10 |
| JSON extraction | 1,000 | 0.334 | 0.033 | 10.17× | 0.228 | 0.231 | 10/10 |
| Bulk append | 1,000 | 0.141 | 0.053 | 2.65× | 0.150 | 0.150 | 10/10 |
| Small commits | 1,000 | 0.030 | 0.029 | 1.06× | 0.038 | 0.037 | 10/10 |
| Indexed update commit | 1,000 | 0.040 | 0.035 | 1.15× | 0.072 | 0.072 | 10/10 |
| Range delete commit | 1,000 | 0.028 | 0.022 | 1.32× | 0.038 | 0.039 | 10/10 |
| Update and delete rollback | 1,000 | 0.042 | 0.029 | 1.46× | 0.038 | 0.037 | 10/10 |
| Key hits and misses | 5,000 | 0.323 | 0.260 | 1.24× | 0.412 | 0.417 | 10/10 |
| Secondary index | 5,000 | 0.168 | 0.081 | 2.08× | 0.287 | 0.286 | 10/10 |
| Primary key ranges | 5,000 | 0.233 | 0.111 | 2.09× | 0.259 | 0.256 | 10/10 |
| Aggregate | 5,000 | 1.558 | 0.093 | 16.75× | 1.393 | 1.407 | 10/10 |
| Numeric filter | 5,000 | 2.244 | 0.177 | 12.70× | 1.354 | 1.359 | 10/10 |
| Text filter | 5,000 | 3.792 | 0.295 | 12.86× | 2.122 | 2.141 | 10/10 |
| Group by | 5,000 | 1.680 | 0.332 | 5.07× | 3.325 | 3.322 | 10/10 |
| Inner join | 5,000 | 0.359 | 0.134 | 2.69× | 0.317 | 0.328 | 10/10 |
| Sort with limit | 5,000 | 0.734 | 0.161 | 4.56× | 1.206 | 1.190 | 10/10 |
| Top 3 per team | 5,000 | 2.048 | 0.116 | 17.66× | 2.062 | 2.076 | 10/10 |
| Filtered aggregate | 5,000 | 0.526 | 0.102 | 5.14× | 0.983 | 0.988 | 10/10 |
| Date bucketing | 5,000 | 0.889 | 0.061 | 14.67× | 0.702 | 0.702 | 10/10 |
| JSON extraction | 5,000 | 1.711 | 0.105 | 16.22× | 1.170 | 1.179 | 10/10 |
| Bulk append | 5,000 | 0.177 | 0.044 | 4.01× | 0.186 | 0.190 | 10/10 |
| Small commits | 5,000 | 0.066 | 0.029 | 2.26× | 0.048 | 0.051 | 10/10 |
| Indexed update commit | 5,000 | 0.081 | 0.048 | 1.71× | 0.145 | 0.148 | 10/10 |
| Range delete commit | 5,000 | 0.062 | 0.027 | 2.31× | 0.080 | 0.073 | 10/10 |
| Update and delete rollback | 5,000 | 0.079 | 0.028 | 2.79× | 0.044 | 0.042 | 10/10 |
| Key hits and misses | 20,000 | 0.350 | 0.279 | 1.25× | 0.428 | 0.434 | 10/10 |
| Secondary index | 20,000 | 0.698 | 0.239 | 2.92× | 1.091 | 1.093 | 10/10 |
| Primary key ranges | 20,000 | 0.239 | 0.116 | 2.05× | 0.261 | 0.267 | 10/10 |
| Aggregate | 20,000 | 6.337 | 0.341 | 18.60× | 5.554 | 5.579 | 10/10 |
| Numeric filter | 20,000 | 9.123 | 0.657 | 13.88× | 5.434 | 5.461 | 10/10 |
| Text filter | 20,000 | 15.318 | 1.194 | 12.83× | 8.422 | 8.480 | 10/10 |
| Group by | 20,000 | 6.683 | 1.141 | 5.86× | 15.197 | 15.259 | 10/10 |
| Inner join | 20,000 | 0.370 | 0.136 | 2.73× | 0.330 | 0.331 | 10/10 |
| Sort with limit | 20,000 | 2.157 | 0.395 | 5.46× | 4.033 | 4.018 | 10/10 |
| Top 3 per team | 20,000 | 9.504 | 0.388 | 24.52× | 8.498 | 8.495 | 10/10 |
| Filtered aggregate | 20,000 | 2.173 | 0.365 | 5.95× | 4.423 | 4.498 | 10/10 |
| Date bucketing | 20,000 | 3.594 | 0.217 | 16.53× | 2.885 | 2.897 | 10/10 |
| JSON extraction | 20,000 | 6.948 | 0.404 | 17.21× | 4.713 | 4.744 | 10/10 |
| Bulk append | 20,000 | 0.313 | 0.051 | 6.19× | 0.294 | 0.296 | 10/10 |
| Small commits | 20,000 | 0.204 | 0.034 | 5.92× | 0.062 | 0.063 | 10/10 |
| Indexed update commit | 20,000 | 0.148 | 0.067 | 2.22× | 0.181 | 0.172 | 10/10 |
| Range delete commit | 20,000 | 0.182 | 0.046 | 3.95× | 0.107 | 0.107 | 10/10 |
| Update and delete rollback | 20,000 | 0.254 | 0.036 | 7.00× | 0.054 | 0.055 | 10/10 |
| Key hits and misses | 100,000 | 0.466 | 0.318 | 1.46× | 0.424 | 0.442 | 10/10 |
| Secondary index | 100,000 | 7.479 | 2.217 | 3.37× | 5.644 | 5.761 | 10/10 |
| Primary key ranges | 100,000 | 0.284 | 0.146 | 1.95× | 0.252 | 0.255 | 10/10 |
| Aggregate | 100,000 | 40.343 | 4.332 | 9.31× | 28.386 | 27.823 | 10/10 |
| Numeric filter | 100,000 | 47.737 | 5.641 | 8.46× | 27.951 | 27.697 | 10/10 |
| Text filter | 100,000 | 94.004 | 11.101 | 8.47× | 43.635 | 43.676 | 10/10 |
| Group by | 100,000 | 36.814 | 10.078 | 3.65× | 102.479 | 101.844 | 10/10 |
| Inner join | 100,000 | 0.404 | 0.158 | 2.56× | 0.325 | 0.319 | 10/10 |
| Sort with limit | 100,000 | 12.594 | 2.944 | 4.28× | 19.003 | 18.932 | 10/10 |
| Top 3 per team | 100,000 | 81.404 | 2.873 | 28.33× | 50.271 | 50.224 | 10/10 |
| Filtered aggregate | 100,000 | 11.566 | 3.369 | 3.43× | 28.397 | 28.255 | 10/10 |
| Date bucketing | 100,000 | 18.529 | 1.958 | 9.46× | 17.941 | 17.973 | 10/10 |
| JSON extraction | 100,000 | 35.371 | 2.446 | 14.46× | 23.860 | 23.836 | 10/10 |
| Bulk append | 100,000 | 1.134 | 0.351 | 3.23× | 0.701 | 0.682 | 10/10 |
| Small commits | 100,000 | 0.866 | 0.046 | 18.85× | 0.060 | 0.064 | 10/10 |
| Indexed update commit | 100,000 | 0.540 | 0.105 | 5.13× | 0.222 | 0.220 | 10/10 |
| Range delete commit | 100,000 | 1.352 | 0.122 | 11.04× | 0.170 | 0.150 | 9/10 |
| Update and delete rollback | 100,000 | 1.433 | 0.051 | 27.93× | 0.064 | 0.061 | 10/10 |
