# Blood performance across revisions

Earlier build `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current build `49330a482b7b37bcd42e75beaf8453ddb56331c5`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 76 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 1.949 | 2.173 | 0.90× | 2.406 | 2.621 | 10/10 |
| Memory bulk insert | 1,000 | 3.639 | 2.488 | 1.46× | 4.393 | 3.362 | 10/10 |
| File bulk create | 1,000 | 11.284 | 10.579 | 1.07× | 4.272 | 3.741 | 0/10 |
| File bulk append | 1,000 | 11.190 | 10.224 | 1.09× | 3.908 | 3.426 | 0/10 |
| File small commits | 1,000 | 33.079 | 33.092 | 1.00× | 4.558 | 4.849 | 0/10 |
| File indexed update commit | 1,000 | 10.244 | 10.044 | 1.02× | 3.257 | 3.410 | 0/10 |
| File range delete commit | 1,000 | 10.392 | 10.502 | 0.99× | 3.287 | 3.328 | 0/10 |
| File update and delete rollback | 1,000 | 2.460 | 2.331 | 1.06× | 2.938 | 3.135 | 10/10 |
| File key hits and misses | 1,000 | 2.703 | 2.703 | 1.00× | 4.532 | 4.672 | 10/10 |
| File secondary index | 1,000 | 2.284 | 2.403 | 0.95× | 2.940 | 3.066 | 10/10 |
| File primary key ranges | 1,000 | 2.434 | 2.407 | 1.01× | 3.307 | 3.455 | 10/10 |
| File aggregate | 1,000 | 2.610 | 2.417 | 1.08× | 2.998 | 3.181 | 10/10 |
| File numeric filter | 1,000 | 2.824 | 2.439 | 1.16× | 3.266 | 3.160 | 10/10 |
| File text filter | 1,000 | 3.146 | 2.426 | 1.30× | 3.294 | 3.317 | 10/10 |
| File group by | 1,000 | 2.701 | 2.463 | 1.10× | 3.428 | 3.650 | 10/10 |
| File inner join | 1,000 | 2.599 | 2.447 | 1.06× | 3.447 | 3.466 | 10/10 |
| File sort with limit | 1,000 | 2.598 | 2.453 | 1.06× | 3.176 | 3.311 | 10/10 |
| File top 3 per team | 1,000 | 2.690 | 2.377 | 1.13× | 3.114 | 3.293 | 10/10 |
| File filtered aggregate | 1,000 | 2.453 | 2.354 | 1.04× | 2.911 | 3.070 | 10/10 |
| File date bucketing | 1,000 | 2.504 | 2.357 | 1.06× | 2.819 | 2.961 | 10/10 |
| File json extraction | 1,000 | 2.697 | 2.410 | 1.12× | 2.973 | 3.094 | 10/10 |
| File reopen and key hit | 1,000 | 2.103 | 2.295 | 0.92× | 2.731 | 2.802 | 10/10 |
| Memory bulk insert | 5,000 | 5.531 | 3.594 | 1.54× | 5.440 | 5.558 | 10/10 |
| File bulk create | 5,000 | 13.822 | 12.048 | 1.15× | 5.890 | 6.042 | 0/10 |
| File bulk append | 5,000 | 11.387 | 10.467 | 1.09× | 3.517 | 3.764 | 0/10 |
| File small commits | 5,000 | 33.934 | 32.467 | 1.05× | 4.496 | 4.872 | 0/10 |
| File indexed update commit | 5,000 | 10.848 | 10.437 | 1.04× | 3.302 | 3.586 | 0/10 |
| File range delete commit | 5,000 | 11.292 | 10.471 | 1.08× | 3.337 | 3.449 | 0/10 |
| File update and delete rollback | 5,000 | 3.038 | 2.385 | 1.27× | 3.056 | 3.242 | 10/10 |
| File key hits and misses | 5,000 | 2.787 | 2.802 | 0.99× | 4.616 | 4.927 | 10/10 |
| File secondary index | 5,000 | 2.691 | 2.520 | 1.07× | 3.313 | 3.454 | 10/10 |
| File primary key ranges | 5,000 | 2.781 | 2.495 | 1.11× | 3.465 | 3.468 | 10/10 |
| File aggregate | 5,000 | 4.476 | 2.462 | 1.82× | 4.264 | 4.259 | 10/10 |
| File numeric filter | 5,000 | 5.282 | 2.683 | 1.97× | 4.176 | 4.195 | 10/10 |
| File text filter | 5,000 | 6.657 | 2.788 | 2.39× | 4.985 | 4.926 | 10/10 |
| File group by | 5,000 | 4.662 | 2.808 | 1.66× | 6.169 | 6.340 | 10/10 |
| File inner join | 5,000 | 2.725 | 2.473 | 1.10× | 3.461 | 3.513 | 10/10 |
| File sort with limit | 5,000 | 3.550 | 2.612 | 1.36× | 4.013 | 4.048 | 10/10 |
| File top 3 per team | 5,000 | 5.020 | 2.557 | 1.96× | 4.797 | 4.857 | 10/10 |
| File filtered aggregate | 5,000 | 3.379 | 2.565 | 1.32× | 3.802 | 3.877 | 10/10 |
| File date bucketing | 5,000 | 3.733 | 2.507 | 1.49× | 3.474 | 3.587 | 10/10 |
| File json extraction | 5,000 | 4.573 | 2.596 | 1.76× | 3.850 | 3.957 | 10/10 |
| File reopen and key hit | 5,000 | 2.123 | 2.284 | 0.93× | 2.642 | 2.817 | 10/10 |
| Memory bulk insert | 20,000 | 16.754 | 7.893 | 2.12× | 14.770 | 14.335 | 10/10 |
| File bulk create | 20,000 | 24.860 | 16.936 | 1.47× | 14.931 | 14.902 | 0/10 |
| File bulk append | 20,000 | 14.595 | 11.852 | 1.23× | 4.216 | 4.526 | 0/10 |
| File small commits | 20,000 | 39.392 | 33.929 | 1.16× | 4.506 | 4.670 | 0/10 |
| File indexed update commit | 20,000 | 14.944 | 11.748 | 1.27× | 3.852 | 4.002 | 0/10 |
| File range delete commit | 20,000 | 14.944 | 11.939 | 1.25× | 3.970 | 3.847 | 0/10 |
| File update and delete rollback | 20,000 | 5.700 | 3.178 | 1.79× | 3.877 | 4.266 | 9/10 |
| File key hits and misses | 20,000 | 2.990 | 3.058 | 0.98× | 4.825 | 5.268 | 10/10 |
| File secondary index | 20,000 | 4.263 | 3.100 | 1.38× | 4.729 | 4.739 | 10/10 |
| File primary key ranges | 20,000 | 2.993 | 2.589 | 1.16× | 3.642 | 3.648 | 10/10 |
| File aggregate | 20,000 | 11.499 | 3.037 | 3.79× | 8.905 | 8.547 | 10/10 |
| File numeric filter | 20,000 | 14.478 | 3.720 | 3.89× | 8.599 | 8.381 | 10/10 |
| File text filter | 20,000 | 20.560 | 4.154 | 4.95× | 11.231 | 11.200 | 10/10 |
| File group by | 20,000 | 11.689 | 3.665 | 3.19× | 18.300 | 18.233 | 10/10 |
| File inner join | 20,000 | 2.854 | 2.606 | 1.10× | 3.470 | 3.679 | 10/10 |
| File sort with limit | 20,000 | 7.192 | 3.199 | 2.25× | 6.893 | 6.958 | 10/10 |
| File top 3 per team | 20,000 | 15.750 | 3.123 | 5.04× | 11.957 | 11.355 | 10/10 |
| File filtered aggregate | 20,000 | 7.346 | 3.116 | 2.36× | 7.555 | 7.338 | 10/10 |
| File date bucketing | 20,000 | 8.785 | 3.032 | 2.90× | 5.966 | 6.002 | 10/10 |
| File json extraction | 20,000 | 12.474 | 3.382 | 3.69× | 7.966 | 7.644 | 10/10 |
| File reopen and key hit | 20,000 | 2.392 | 2.438 | 0.98× | 2.940 | 2.969 | 10/10 |
| Memory bulk insert | 100,000 | 80.510 | 31.318 | 2.57× | 67.693 | 67.065 | 10/10 |
| File bulk create | 100,000 | 92.622 | 43.652 | 2.12× | 68.375 | 68.609 | 10/10 |
| File bulk append | 100,000 | 39.154 | 15.955 | 2.45× | 7.554 | 7.873 | 0/10 |
| File small commits | 100,000 | 79.633 | 41.424 | 1.92× | 5.228 | 5.240 | 0/10 |
| File indexed update commit | 100,000 | 36.866 | 16.242 | 2.27× | 5.310 | 5.541 | 0/10 |
| File range delete commit | 100,000 | 37.605 | 16.417 | 2.29× | 5.175 | 5.523 | 0/10 |
| File update and delete rollback | 100,000 | 23.049 | 3.162 | 7.29× | 4.267 | 4.179 | 10/10 |
| File key hits and misses | 100,000 | 3.467 | 3.192 | 1.09× | 5.278 | 5.473 | 10/10 |
| File secondary index | 100,000 | 13.362 | 5.313 | 2.52× | 19.400 | 18.711 | 10/10 |
| File primary key ranges | 100,000 | 4.385 | 2.852 | 1.54× | 4.963 | 3.877 | 10/10 |
| File aggregate | 100,000 | 63.272 | 5.554 | 11.39× | 34.959 | 33.518 | 10/10 |
| File numeric filter | 100,000 | 69.756 | 8.963 | 7.78× | 34.308 | 33.691 | 10/10 |
| File text filter | 100,000 | 111.989 | 12.718 | 8.81× | 48.137 | 49.877 | 10/10 |
| File group by | 100,000 | 58.646 | 9.043 | 6.49× | 108.339 | 107.828 | 10/10 |
| File inner join | 100,000 | 3.268 | 2.740 | 1.19× | 3.899 | 3.946 | 10/10 |
| File sort with limit | 100,000 | 31.892 | 6.126 | 5.21× | 24.538 | 24.455 | 10/10 |
| File top 3 per team | 100,000 | 104.296 | 6.372 | 16.37× | 53.836 | 53.596 | 10/10 |
| File filtered aggregate | 100,000 | 35.130 | 6.322 | 5.56× | 32.960 | 32.873 | 10/10 |
| File date bucketing | 100,000 | 40.890 | 5.758 | 7.10× | 22.329 | 22.709 | 10/10 |
| File json extraction | 100,000 | 58.824 | 7.439 | 7.91× | 27.715 | 27.041 | 10/10 |
| File reopen and key hit | 100,000 | 2.857 | 2.632 | 1.09× | 3.123 | 3.177 | 10/10 |

## In-memory SQL time

Blood's median fell in 72 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.302 | 0.266 | 1.14× | 0.387 | 0.380 | 10/10 |
| Secondary index | 1,000 | 0.057 | 0.051 | 1.13× | 0.086 | 0.085 | 10/10 |
| Primary key ranges | 1,000 | 0.218 | 0.115 | 1.90× | 0.237 | 0.234 | 10/10 |
| Aggregate | 1,000 | 0.308 | 0.037 | 8.26× | 0.282 | 0.277 | 10/10 |
| Numeric filter | 1,000 | 0.441 | 0.061 | 7.26× | 0.275 | 0.276 | 10/10 |
| Text filter | 1,000 | 0.748 | 0.086 | 8.69× | 0.428 | 0.427 | 10/10 |
| Group by | 1,000 | 0.363 | 0.119 | 3.05× | 0.646 | 0.635 | 10/10 |
| Inner join | 1,000 | 0.343 | 0.140 | 2.45× | 0.304 | 0.302 | 10/10 |
| Sort with limit | 1,000 | 0.286 | 0.090 | 3.17× | 0.365 | 0.367 | 10/10 |
| Top 3 per team | 1,000 | 0.375 | 0.063 | 5.99× | 0.404 | 0.402 | 10/10 |
| Filtered aggregate | 1,000 | 0.123 | 0.057 | 2.17× | 0.203 | 0.208 | 10/10 |
| Date bucketing | 1,000 | 0.179 | 0.037 | 4.80× | 0.143 | 0.150 | 10/10 |
| JSON extraction | 1,000 | 0.334 | 0.037 | 8.96× | 0.228 | 0.234 | 10/10 |
| Bulk append | 1,000 | 0.141 | 0.055 | 2.57× | 0.150 | 0.149 | 10/10 |
| Small commits | 1,000 | 0.030 | 0.028 | 1.07× | 0.038 | 0.037 | 10/10 |
| Indexed update commit | 1,000 | 0.040 | 0.033 | 1.21× | 0.072 | 0.072 | 10/10 |
| Range delete commit | 1,000 | 0.028 | 0.022 | 1.27× | 0.038 | 0.039 | 10/10 |
| Update and delete rollback | 1,000 | 0.042 | 0.031 | 1.34× | 0.038 | 0.038 | 9/10 |
| Key hits and misses | 5,000 | 0.323 | 0.262 | 1.23× | 0.412 | 0.392 | 10/10 |
| Secondary index | 5,000 | 0.168 | 0.083 | 2.03× | 0.287 | 0.278 | 10/10 |
| Primary key ranges | 5,000 | 0.233 | 0.112 | 2.09× | 0.259 | 0.249 | 10/10 |
| Aggregate | 5,000 | 1.558 | 0.091 | 17.07× | 1.393 | 1.367 | 10/10 |
| Numeric filter | 5,000 | 2.244 | 0.174 | 12.90× | 1.354 | 1.345 | 10/10 |
| Text filter | 5,000 | 3.792 | 0.293 | 12.92× | 2.122 | 2.074 | 10/10 |
| Group by | 5,000 | 1.680 | 0.314 | 5.36× | 3.325 | 3.260 | 10/10 |
| Inner join | 5,000 | 0.359 | 0.133 | 2.70× | 0.317 | 0.314 | 10/10 |
| Sort with limit | 5,000 | 0.734 | 0.156 | 4.71× | 1.206 | 1.169 | 10/10 |
| Top 3 per team | 5,000 | 2.048 | 0.116 | 17.68× | 2.062 | 2.010 | 10/10 |
| Filtered aggregate | 5,000 | 0.526 | 0.101 | 5.22× | 0.983 | 0.968 | 10/10 |
| Date bucketing | 5,000 | 0.889 | 0.064 | 13.88× | 0.702 | 0.686 | 10/10 |
| JSON extraction | 5,000 | 1.711 | 0.104 | 16.47× | 1.170 | 1.149 | 10/10 |
| Bulk append | 5,000 | 0.177 | 0.045 | 3.96× | 0.186 | 0.183 | 10/10 |
| Small commits | 5,000 | 0.066 | 0.029 | 2.26× | 0.048 | 0.047 | 10/10 |
| Indexed update commit | 5,000 | 0.081 | 0.048 | 1.69× | 0.145 | 0.143 | 10/10 |
| Range delete commit | 5,000 | 0.062 | 0.028 | 2.18× | 0.080 | 0.072 | 10/10 |
| Update and delete rollback | 5,000 | 0.079 | 0.034 | 2.30× | 0.044 | 0.044 | 10/10 |
| Key hits and misses | 20,000 | 0.350 | 0.265 | 1.32× | 0.428 | 0.426 | 10/10 |
| Secondary index | 20,000 | 0.698 | 0.234 | 2.99× | 1.091 | 1.075 | 10/10 |
| Primary key ranges | 20,000 | 0.239 | 0.118 | 2.03× | 0.261 | 0.271 | 10/10 |
| Aggregate | 20,000 | 6.337 | 0.322 | 19.69× | 5.554 | 5.551 | 10/10 |
| Numeric filter | 20,000 | 9.123 | 0.639 | 14.27× | 5.434 | 5.379 | 10/10 |
| Text filter | 20,000 | 15.318 | 1.181 | 12.97× | 8.422 | 8.445 | 10/10 |
| Group by | 20,000 | 6.683 | 1.097 | 6.09× | 15.197 | 15.099 | 10/10 |
| Inner join | 20,000 | 0.370 | 0.139 | 2.66× | 0.330 | 0.332 | 10/10 |
| Sort with limit | 20,000 | 2.157 | 0.365 | 5.90× | 4.033 | 4.055 | 10/10 |
| Top 3 per team | 20,000 | 9.504 | 0.358 | 26.58× | 8.498 | 8.409 | 10/10 |
| Filtered aggregate | 20,000 | 2.173 | 0.334 | 6.51× | 4.423 | 4.390 | 10/10 |
| Date bucketing | 20,000 | 3.594 | 0.215 | 16.69× | 2.885 | 2.853 | 10/10 |
| JSON extraction | 20,000 | 6.948 | 0.393 | 17.67× | 4.713 | 4.699 | 10/10 |
| Bulk append | 20,000 | 0.313 | 0.052 | 6.03× | 0.294 | 0.292 | 10/10 |
| Small commits | 20,000 | 0.204 | 0.036 | 5.74× | 0.062 | 0.062 | 10/10 |
| Indexed update commit | 20,000 | 0.148 | 0.060 | 2.49× | 0.181 | 0.175 | 10/10 |
| Range delete commit | 20,000 | 0.182 | 0.044 | 4.14× | 0.107 | 0.107 | 10/10 |
| Update and delete rollback | 20,000 | 0.254 | 0.037 | 6.89× | 0.054 | 0.053 | 10/10 |
| Key hits and misses | 100,000 | 0.466 | 0.313 | 1.49× | 0.424 | 0.434 | 10/10 |
| Secondary index | 100,000 | 7.479 | 2.239 | 3.34× | 5.644 | 5.626 | 10/10 |
| Primary key ranges | 100,000 | 0.284 | 0.143 | 1.98× | 0.252 | 0.259 | 10/10 |
| Aggregate | 100,000 | 40.343 | 4.292 | 9.40× | 28.386 | 27.581 | 10/10 |
| Numeric filter | 100,000 | 47.737 | 5.750 | 8.30× | 27.951 | 27.515 | 10/10 |
| Text filter | 100,000 | 94.004 | 11.151 | 8.43× | 43.635 | 43.142 | 10/10 |
| Group by | 100,000 | 36.814 | 10.317 | 3.57× | 102.479 | 102.096 | 10/10 |
| Inner join | 100,000 | 0.404 | 0.154 | 2.63× | 0.325 | 0.325 | 10/10 |
| Sort with limit | 100,000 | 12.594 | 2.846 | 4.43× | 19.003 | 19.035 | 10/10 |
| Top 3 per team | 100,000 | 81.404 | 3.156 | 25.79× | 50.271 | 50.532 | 10/10 |
| Filtered aggregate | 100,000 | 11.566 | 3.485 | 3.32× | 28.397 | 28.224 | 10/10 |
| Date bucketing | 100,000 | 18.529 | 2.036 | 9.10× | 17.941 | 17.660 | 10/10 |
| JSON extraction | 100,000 | 35.371 | 2.367 | 14.94× | 23.860 | 23.666 | 10/10 |
| Bulk append | 100,000 | 1.134 | 0.366 | 3.09× | 0.701 | 0.683 | 10/10 |
| Small commits | 100,000 | 0.866 | 0.046 | 18.71× | 0.060 | 0.064 | 10/10 |
| Indexed update commit | 100,000 | 0.540 | 0.105 | 5.13× | 0.222 | 0.223 | 10/10 |
| Range delete commit | 100,000 | 1.352 | 0.115 | 11.74× | 0.170 | 0.148 | 10/10 |
| Update and delete rollback | 100,000 | 1.433 | 0.049 | 29.51× | 0.064 | 0.062 | 10/10 |
