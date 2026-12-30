# Blood performance across revisions

Earlier build `d6acbda205e1489e8417c089d5a8c1301fb5a38f` and current build `fe9dd531e307a5f5037c07a9616a318600ce4358`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 78 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.080 | 2.047 | 1.02× | 2.222 | 2.140 | 10/10 |
| Memory bulk insert | 1,000 | 2.257 | 2.610 | 0.86× | 2.806 | 3.189 | 9/10 |
| File bulk create | 1,000 | 10.607 | 10.585 | 1.00× | 3.406 | 3.381 | 0/10 |
| File bulk append | 1,000 | 10.536 | 10.604 | 0.99× | 3.343 | 3.145 | 0/10 |
| File small commits | 1,000 | 34.063 | 33.982 | 1.00× | 4.312 | 4.210 | 0/10 |
| File indexed update commit | 1,000 | 10.205 | 10.389 | 0.98× | 3.287 | 3.039 | 0/10 |
| File range delete commit | 1,000 | 10.115 | 9.734 | 1.04× | 2.852 | 2.831 | 0/10 |
| File update and delete rollback | 1,000 | 2.949 | 2.327 | 1.27× | 3.005 | 2.713 | 10/10 |
| File key hits and misses | 1,000 | 3.010 | 2.909 | 1.03× | 4.840 | 4.663 | 10/10 |
| File secondary index | 1,000 | 2.546 | 2.715 | 0.94× | 2.928 | 3.253 | 10/10 |
| File primary key ranges | 1,000 | 2.714 | 2.720 | 1.00× | 3.149 | 3.371 | 10/10 |
| File aggregate | 1,000 | 3.134 | 2.460 | 1.27× | 3.468 | 2.904 | 10/10 |
| File numeric filter | 1,000 | 2.546 | 2.520 | 1.01× | 2.872 | 2.994 | 10/10 |
| File text filter | 1,000 | 2.524 | 2.491 | 1.01× | 3.037 | 3.086 | 10/10 |
| File group by | 1,000 | 2.522 | 2.489 | 1.01× | 3.241 | 3.147 | 10/10 |
| File inner join | 1,000 | 2.604 | 2.337 | 1.11× | 3.350 | 3.154 | 10/10 |
| File sort with limit | 1,000 | 2.904 | 2.456 | 1.18× | 3.599 | 2.952 | 9/10 |
| File top 3 per team | 1,000 | 2.995 | 2.366 | 1.27× | 3.716 | 2.912 | 10/10 |
| File filtered aggregate | 1,000 | 2.610 | 2.455 | 1.06× | 2.921 | 2.713 | 10/10 |
| File date bucketing | 1,000 | 2.459 | 2.284 | 1.08× | 2.746 | 2.539 | 10/10 |
| File json extraction | 1,000 | 2.749 | 2.273 | 1.21× | 3.000 | 2.621 | 9/10 |
| File reopen and key hit | 1,000 | 2.393 | 2.211 | 1.08× | 2.572 | 2.412 | 10/10 |
| Memory bulk insert | 5,000 | 3.948 | 3.441 | 1.15× | 4.958 | 4.657 | 10/10 |
| File bulk create | 5,000 | 11.510 | 11.768 | 0.98× | 5.694 | 5.124 | 0/10 |
| File bulk append | 5,000 | 11.006 | 10.476 | 1.05× | 3.521 | 3.233 | 0/10 |
| File small commits | 5,000 | 33.381 | 32.945 | 1.01× | 4.422 | 4.304 | 0/10 |
| File indexed update commit | 5,000 | 10.743 | 10.188 | 1.05× | 3.411 | 3.329 | 0/10 |
| File range delete commit | 5,000 | 10.825 | 10.923 | 0.99× | 3.162 | 3.383 | 0/10 |
| File update and delete rollback | 5,000 | 2.654 | 2.473 | 1.07× | 2.880 | 2.797 | 10/10 |
| File key hits and misses | 5,000 | 4.363 | 2.741 | 1.59× | 5.810 | 4.470 | 10/10 |
| File secondary index | 5,000 | 3.817 | 2.451 | 1.56× | 4.310 | 2.989 | 10/10 |
| File primary key ranges | 5,000 | 3.883 | 2.356 | 1.65× | 4.185 | 2.938 | 10/10 |
| File aggregate | 5,000 | 3.477 | 2.360 | 1.47× | 5.012 | 3.587 | 10/10 |
| File numeric filter | 5,000 | 3.252 | 2.619 | 1.24× | 4.205 | 3.710 | 10/10 |
| File text filter | 5,000 | 2.988 | 2.734 | 1.09× | 4.865 | 4.261 | 10/10 |
| File group by | 5,000 | 3.051 | 2.594 | 1.18× | 5.920 | 5.451 | 10/10 |
| File inner join | 5,000 | 2.888 | 2.343 | 1.23× | 3.249 | 2.969 | 10/10 |
| File sort with limit | 5,000 | 2.926 | 2.534 | 1.15× | 4.045 | 3.572 | 10/10 |
| File top 3 per team | 5,000 | 3.037 | 2.439 | 1.25× | 4.280 | 4.102 | 10/10 |
| File filtered aggregate | 5,000 | 2.818 | 2.406 | 1.17× | 3.533 | 3.265 | 10/10 |
| File date bucketing | 5,000 | 2.789 | 2.425 | 1.15× | 3.899 | 3.127 | 10/10 |
| File json extraction | 5,000 | 3.528 | 2.489 | 1.42× | 3.764 | 3.435 | 10/10 |
| File reopen and key hit | 5,000 | 2.307 | 2.152 | 1.07× | 2.527 | 2.365 | 10/10 |
| Memory bulk insert | 20,000 | 8.690 | 7.814 | 1.11× | 13.049 | 12.173 | 10/10 |
| File bulk create | 20,000 | 18.438 | 15.808 | 1.17× | 13.664 | 12.706 | 0/10 |
| File bulk append | 20,000 | 12.055 | 10.954 | 1.10× | 4.521 | 3.849 | 0/10 |
| File small commits | 20,000 | 34.129 | 33.791 | 1.01× | 4.833 | 4.179 | 0/10 |
| File indexed update commit | 20,000 | 12.621 | 10.672 | 1.18× | 4.920 | 3.411 | 0/10 |
| File range delete commit | 20,000 | 12.304 | 11.148 | 1.10× | 4.131 | 3.236 | 0/10 |
| File update and delete rollback | 20,000 | 3.758 | 2.882 | 1.30× | 3.951 | 2.888 | 7/10 |
| File key hits and misses | 20,000 | 2.938 | 2.711 | 1.08× | 4.418 | 4.315 | 10/10 |
| File secondary index | 20,000 | 4.067 | 2.858 | 1.42× | 4.674 | 4.057 | 10/10 |
| File primary key ranges | 20,000 | 2.816 | 2.430 | 1.16× | 3.136 | 2.991 | 10/10 |
| File aggregate | 20,000 | 3.230 | 2.947 | 1.10× | 7.440 | 7.174 | 10/10 |
| File numeric filter | 20,000 | 3.985 | 3.630 | 1.10× | 7.736 | 7.551 | 10/10 |
| File text filter | 20,000 | 4.474 | 4.081 | 1.10× | 10.030 | 9.914 | 10/10 |
| File group by | 20,000 | 3.841 | 3.587 | 1.07× | 16.521 | 16.441 | 10/10 |
| File inner join | 20,000 | 2.617 | 2.421 | 1.08× | 3.209 | 3.049 | 10/10 |
| File sort with limit | 20,000 | 3.437 | 3.367 | 1.02× | 6.244 | 6.134 | 10/10 |
| File top 3 per team | 20,000 | 3.460 | 3.071 | 1.13× | 10.343 | 9.507 | 10/10 |
| File filtered aggregate | 20,000 | 3.340 | 3.072 | 1.09× | 6.664 | 6.488 | 10/10 |
| File date bucketing | 20,000 | 3.405 | 2.892 | 1.18× | 5.436 | 5.057 | 10/10 |
| File json extraction | 20,000 | 4.061 | 3.418 | 1.19× | 7.119 | 6.577 | 10/10 |
| File reopen and key hit | 20,000 | 2.366 | 2.274 | 1.04× | 2.598 | 2.441 | 10/10 |
| Memory bulk insert | 100,000 | 34.322 | 31.835 | 1.08× | 59.930 | 57.061 | 10/10 |
| File bulk create | 100,000 | 45.378 | 43.613 | 1.04× | 58.672 | 58.115 | 10/10 |
| File bulk append | 100,000 | 17.398 | 15.925 | 1.09× | 7.136 | 6.898 | 0/10 |
| File small commits | 100,000 | 46.372 | 40.425 | 1.15× | 5.082 | 4.551 | 0/10 |
| File indexed update commit | 100,000 | 16.690 | 15.799 | 1.06× | 4.972 | 4.667 | 0/10 |
| File range delete commit | 100,000 | 16.927 | 15.136 | 1.12× | 4.844 | 4.692 | 0/10 |
| File update and delete rollback | 100,000 | 7.308 | 5.400 | 1.35× | 4.185 | 3.623 | 0/10 |
| File key hits and misses | 100,000 | 3.189 | 3.021 | 1.06× | 4.742 | 4.688 | 10/10 |
| File secondary index | 100,000 | 9.061 | 5.208 | 1.74× | 17.007 | 16.797 | 10/10 |
| File primary key ranges | 100,000 | 3.222 | 2.675 | 1.20× | 3.604 | 3.278 | 10/10 |
| File aggregate | 100,000 | 6.868 | 5.930 | 1.16× | 28.644 | 28.384 | 10/10 |
| File numeric filter | 100,000 | 11.209 | 9.160 | 1.22× | 32.461 | 31.097 | 10/10 |
| File text filter | 100,000 | 13.617 | 11.941 | 1.14× | 43.977 | 42.903 | 10/10 |
| File group by | 100,000 | 10.306 | 9.139 | 1.13× | 101.296 | 100.614 | 10/10 |
| File inner join | 100,000 | 3.422 | 2.576 | 1.33× | 4.041 | 3.336 | 10/10 |
| File sort with limit | 100,000 | 8.920 | 7.494 | 1.19× | 22.686 | 21.079 | 10/10 |
| File top 3 per team | 100,000 | 8.096 | 6.549 | 1.24× | 46.560 | 45.987 | 10/10 |
| File filtered aggregate | 100,000 | 8.308 | 7.158 | 1.16× | 31.249 | 32.053 | 10/10 |
| File date bucketing | 100,000 | 7.954 | 5.737 | 1.39× | 21.010 | 19.647 | 10/10 |
| File json extraction | 100,000 | 9.826 | 8.274 | 1.19× | 24.348 | 23.466 | 10/10 |
| File reopen and key hit | 100,000 | 2.565 | 2.491 | 1.03× | 2.931 | 2.725 | 10/10 |

## In-memory SQL time

Blood's median fell in 59 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.287 | 0.267 | 1.08× | 0.326 | 0.324 | 10/10 |
| Secondary index | 1,000 | 0.054 | 0.049 | 1.10× | 0.082 | 0.081 | 10/10 |
| Primary key ranges | 1,000 | 0.115 | 0.115 | 1.00× | 0.217 | 0.220 | 10/10 |
| Aggregate | 1,000 | 0.039 | 0.038 | 1.04× | 0.230 | 0.233 | 10/10 |
| Numeric filter | 1,000 | 0.060 | 0.060 | 0.99× | 0.248 | 0.254 | 10/10 |
| Text filter | 1,000 | 0.086 | 0.085 | 1.01× | 0.373 | 0.378 | 10/10 |
| Group by | 1,000 | 0.115 | 0.115 | 1.01× | 0.584 | 0.605 | 10/10 |
| Inner join | 1,000 | 0.137 | 0.135 | 1.01× | 0.281 | 0.280 | 10/10 |
| Sort with limit | 1,000 | 0.091 | 0.090 | 1.01× | 0.332 | 0.339 | 10/10 |
| Top 3 per team | 1,000 | 0.071 | 0.060 | 1.19× | 0.390 | 0.344 | 10/10 |
| Filtered aggregate | 1,000 | 0.053 | 0.046 | 1.15× | 0.194 | 0.175 | 10/10 |
| Date bucketing | 1,000 | 0.027 | 0.027 | 1.01× | 0.130 | 0.128 | 10/10 |
| JSON extraction | 1,000 | 0.035 | 0.033 | 1.06× | 0.206 | 0.202 | 10/10 |
| Bulk append | 1,000 | 0.055 | 0.052 | 1.05× | 0.141 | 0.140 | 10/10 |
| Small commits | 1,000 | 0.030 | 0.029 | 1.03× | 0.037 | 0.036 | 10/10 |
| Indexed update commit | 1,000 | 0.035 | 0.033 | 1.07× | 0.071 | 0.070 | 10/10 |
| Range delete commit | 1,000 | 0.026 | 0.021 | 1.22× | 0.043 | 0.041 | 10/10 |
| Update and delete rollback | 1,000 | 0.030 | 0.028 | 1.09× | 0.042 | 0.041 | 10/10 |
| Key hits and misses | 5,000 | 0.288 | 0.259 | 1.11× | 0.355 | 0.353 | 10/10 |
| Secondary index | 5,000 | 0.093 | 0.082 | 1.13× | 0.277 | 0.271 | 10/10 |
| Primary key ranges | 5,000 | 0.122 | 0.111 | 1.10× | 0.233 | 0.236 | 10/10 |
| Aggregate | 5,000 | 0.099 | 0.092 | 1.08× | 1.169 | 1.167 | 10/10 |
| Numeric filter | 5,000 | 0.183 | 0.173 | 1.06× | 1.238 | 1.228 | 10/10 |
| Text filter | 5,000 | 0.303 | 0.306 | 0.99× | 1.853 | 1.836 | 10/10 |
| Group by | 5,000 | 0.311 | 0.318 | 0.98× | 3.010 | 2.953 | 10/10 |
| Inner join | 5,000 | 0.136 | 0.133 | 1.02× | 0.296 | 0.300 | 10/10 |
| Sort with limit | 5,000 | 0.186 | 0.161 | 1.15× | 1.101 | 1.030 | 10/10 |
| Top 3 per team | 5,000 | 0.123 | 0.118 | 1.04× | 1.709 | 1.693 | 10/10 |
| Filtered aggregate | 5,000 | 0.104 | 0.096 | 1.08× | 0.873 | 0.855 | 10/10 |
| Date bucketing | 5,000 | 0.068 | 0.064 | 1.06× | 0.617 | 0.625 | 10/10 |
| JSON extraction | 5,000 | 0.109 | 0.103 | 1.05× | 1.014 | 1.014 | 10/10 |
| Bulk append | 5,000 | 0.049 | 0.044 | 1.12× | 0.183 | 0.178 | 10/10 |
| Small commits | 5,000 | 0.032 | 0.030 | 1.09× | 0.048 | 0.050 | 10/10 |
| Indexed update commit | 5,000 | 0.055 | 0.048 | 1.14× | 0.145 | 0.150 | 10/10 |
| Range delete commit | 5,000 | 0.040 | 0.026 | 1.55× | 0.083 | 0.081 | 10/10 |
| Update and delete rollback | 5,000 | 0.038 | 0.031 | 1.24× | 0.052 | 0.048 | 10/10 |
| Key hits and misses | 20,000 | 0.313 | 0.274 | 1.14× | 0.366 | 0.367 | 10/10 |
| Secondary index | 20,000 | 0.256 | 0.244 | 1.05× | 1.046 | 1.044 | 10/10 |
| Primary key ranges | 20,000 | 0.117 | 0.120 | 0.97× | 0.247 | 0.244 | 10/10 |
| Aggregate | 20,000 | 0.339 | 0.337 | 1.00× | 4.761 | 4.641 | 10/10 |
| Numeric filter | 20,000 | 0.664 | 0.660 | 1.01× | 4.922 | 4.932 | 10/10 |
| Text filter | 20,000 | 1.203 | 1.196 | 1.01× | 7.375 | 7.365 | 10/10 |
| Group by | 20,000 | 1.220 | 1.136 | 1.07× | 14.280 | 14.020 | 10/10 |
| Inner join | 20,000 | 0.137 | 0.144 | 0.95× | 0.312 | 0.310 | 10/10 |
| Sort with limit | 20,000 | 0.392 | 0.390 | 1.01× | 3.451 | 3.429 | 10/10 |
| Top 3 per team | 20,000 | 0.414 | 0.386 | 1.07× | 7.077 | 6.951 | 10/10 |
| Filtered aggregate | 20,000 | 0.348 | 0.340 | 1.03× | 3.857 | 3.920 | 10/10 |
| Date bucketing | 20,000 | 0.225 | 0.216 | 1.04× | 2.490 | 2.512 | 10/10 |
| JSON extraction | 20,000 | 0.400 | 0.403 | 0.99× | 4.034 | 4.059 | 10/10 |
| Bulk append | 20,000 | 0.057 | 0.049 | 1.17× | 0.296 | 0.282 | 10/10 |
| Small commits | 20,000 | 0.033 | 0.034 | 0.98× | 0.062 | 0.061 | 10/10 |
| Indexed update commit | 20,000 | 0.067 | 0.065 | 1.02× | 0.173 | 0.172 | 10/10 |
| Range delete commit | 20,000 | 0.049 | 0.046 | 1.05× | 0.113 | 0.112 | 10/10 |
| Update and delete rollback | 20,000 | 0.039 | 0.035 | 1.10× | 0.059 | 0.057 | 10/10 |
| Key hits and misses | 100,000 | 0.360 | 0.316 | 1.14× | 0.375 | 0.365 | 10/10 |
| Secondary index | 100,000 | 2.685 | 2.166 | 1.24× | 5.362 | 5.305 | 10/10 |
| Primary key ranges | 100,000 | 0.146 | 0.147 | 0.99× | 0.235 | 0.242 | 10/10 |
| Aggregate | 100,000 | 4.574 | 4.265 | 1.07× | 23.577 | 23.778 | 10/10 |
| Numeric filter | 100,000 | 6.312 | 5.765 | 1.09× | 24.927 | 24.968 | 10/10 |
| Text filter | 100,000 | 11.459 | 11.023 | 1.04× | 37.027 | 37.458 | 10/10 |
| Group by | 100,000 | 11.936 | 10.148 | 1.18× | 96.184 | 95.938 | 10/10 |
| Inner join | 100,000 | 0.154 | 0.159 | 0.97× | 0.301 | 0.303 | 10/10 |
| Sort with limit | 100,000 | 3.074 | 2.953 | 1.04× | 16.254 | 16.346 | 10/10 |
| Top 3 per team | 100,000 | 3.391 | 3.239 | 1.05× | 41.966 | 42.358 | 10/10 |
| Filtered aggregate | 100,000 | 3.985 | 3.287 | 1.21× | 26.461 | 26.192 | 10/10 |
| Date bucketing | 100,000 | 2.322 | 1.966 | 1.18× | 16.674 | 15.979 | 10/10 |
| JSON extraction | 100,000 | 2.702 | 2.411 | 1.12× | 20.748 | 20.528 | 10/10 |
| Bulk append | 100,000 | 0.400 | 0.371 | 1.08× | 0.658 | 0.642 | 10/10 |
| Small commits | 100,000 | 0.045 | 0.050 | 0.91× | 0.063 | 0.064 | 10/10 |
| Indexed update commit | 100,000 | 0.104 | 0.118 | 0.89× | 0.212 | 0.219 | 10/10 |
| Range delete commit | 100,000 | 0.133 | 0.136 | 0.98× | 0.146 | 0.146 | 10/10 |
| Update and delete rollback | 100,000 | 0.054 | 0.051 | 1.06× | 0.069 | 0.069 | 10/10 |
