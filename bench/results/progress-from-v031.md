# Blood performance across revisions

Earlier build `fe9dd531e307a5f5037c07a9616a318600ce4358` and current build `49330a482b7b37bcd42e75beaf8453ddb56331c5`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 26 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.047 | 2.151 | 0.95× | 2.140 | 2.323 | 9/10 |
| Memory bulk insert | 1,000 | 2.610 | 2.467 | 1.06× | 3.189 | 2.899 | 10/10 |
| File bulk create | 1,000 | 10.585 | 10.538 | 1.00× | 3.381 | 3.456 | 0/10 |
| File bulk append | 1,000 | 10.604 | 9.860 | 1.08× | 3.145 | 3.088 | 0/10 |
| File small commits | 1,000 | 33.982 | 34.064 | 1.00× | 4.210 | 4.493 | 0/10 |
| File indexed update commit | 1,000 | 10.389 | 10.540 | 0.99× | 3.039 | 3.128 | 0/10 |
| File range delete commit | 1,000 | 9.734 | 10.431 | 0.93× | 2.831 | 3.000 | 0/10 |
| File update and delete rollback | 1,000 | 2.327 | 2.371 | 0.98× | 2.713 | 2.834 | 10/10 |
| File key hits and misses | 1,000 | 2.909 | 2.841 | 1.02× | 4.663 | 4.320 | 10/10 |
| File secondary index | 1,000 | 2.715 | 2.410 | 1.13× | 3.253 | 2.748 | 10/10 |
| File primary key ranges | 1,000 | 2.720 | 2.433 | 1.12× | 3.371 | 3.052 | 10/10 |
| File aggregate | 1,000 | 2.460 | 2.470 | 1.00× | 2.904 | 2.777 | 10/10 |
| File numeric filter | 1,000 | 2.520 | 2.458 | 1.03× | 2.994 | 2.854 | 10/10 |
| File text filter | 1,000 | 2.491 | 2.491 | 1.00× | 3.086 | 2.964 | 10/10 |
| File group by | 1,000 | 2.489 | 2.558 | 0.97× | 3.147 | 3.211 | 10/10 |
| File inner join | 1,000 | 2.337 | 2.533 | 0.92× | 3.154 | 3.272 | 10/10 |
| File sort with limit | 1,000 | 2.456 | 2.482 | 0.99× | 2.952 | 2.981 | 10/10 |
| File top 3 per team | 1,000 | 2.366 | 2.437 | 0.97× | 2.912 | 2.928 | 10/10 |
| File filtered aggregate | 1,000 | 2.455 | 2.431 | 1.01× | 2.713 | 2.721 | 10/10 |
| File date bucketing | 1,000 | 2.284 | 2.430 | 0.94× | 2.539 | 2.727 | 10/10 |
| File json extraction | 1,000 | 2.273 | 2.748 | 0.83× | 2.621 | 3.188 | 10/10 |
| File reopen and key hit | 1,000 | 2.211 | 2.336 | 0.95× | 2.412 | 2.539 | 9/10 |
| Memory bulk insert | 5,000 | 3.441 | 3.628 | 0.95× | 4.657 | 4.780 | 10/10 |
| File bulk create | 5,000 | 11.768 | 11.370 | 1.04× | 5.124 | 5.220 | 0/10 |
| File bulk append | 5,000 | 10.476 | 10.223 | 1.02× | 3.233 | 3.451 | 0/10 |
| File small commits | 5,000 | 32.945 | 33.173 | 0.99× | 4.304 | 4.693 | 0/10 |
| File indexed update commit | 5,000 | 10.188 | 10.596 | 0.96× | 3.329 | 3.315 | 0/10 |
| File range delete commit | 5,000 | 10.923 | 10.429 | 1.05× | 3.383 | 3.086 | 0/10 |
| File update and delete rollback | 5,000 | 2.473 | 2.386 | 1.04× | 2.797 | 2.879 | 10/10 |
| File key hits and misses | 5,000 | 2.741 | 2.739 | 1.00× | 4.470 | 4.532 | 10/10 |
| File secondary index | 5,000 | 2.451 | 2.606 | 0.94× | 2.989 | 3.193 | 10/10 |
| File primary key ranges | 5,000 | 2.356 | 2.505 | 0.94× | 2.938 | 3.204 | 10/10 |
| File aggregate | 5,000 | 2.360 | 2.605 | 0.91× | 3.587 | 3.865 | 10/10 |
| File numeric filter | 5,000 | 2.619 | 2.864 | 0.91× | 3.710 | 4.021 | 10/10 |
| File text filter | 5,000 | 2.734 | 2.997 | 0.91× | 4.261 | 4.805 | 9/10 |
| File group by | 5,000 | 2.594 | 2.943 | 0.88× | 5.451 | 5.966 | 10/10 |
| File inner join | 5,000 | 2.343 | 2.981 | 0.79× | 2.969 | 3.634 | 10/10 |
| File sort with limit | 5,000 | 2.534 | 3.057 | 0.83× | 3.572 | 4.081 | 10/10 |
| File top 3 per team | 5,000 | 2.439 | 2.939 | 0.83× | 4.102 | 4.712 | 10/10 |
| File filtered aggregate | 5,000 | 2.406 | 2.709 | 0.89× | 3.265 | 3.553 | 10/10 |
| File date bucketing | 5,000 | 2.425 | 2.587 | 0.94× | 3.127 | 3.251 | 10/10 |
| File json extraction | 5,000 | 2.489 | 2.661 | 0.94× | 3.435 | 3.660 | 10/10 |
| File reopen and key hit | 5,000 | 2.152 | 2.296 | 0.94× | 2.365 | 2.551 | 10/10 |
| Memory bulk insert | 20,000 | 7.814 | 7.816 | 1.00× | 12.173 | 12.092 | 10/10 |
| File bulk create | 20,000 | 15.808 | 16.606 | 0.95× | 12.706 | 12.723 | 0/10 |
| File bulk append | 20,000 | 10.954 | 11.610 | 0.94× | 3.849 | 4.498 | 0/10 |
| File small commits | 20,000 | 33.791 | 34.878 | 0.97× | 4.179 | 4.560 | 0/10 |
| File indexed update commit | 20,000 | 10.672 | 11.613 | 0.92× | 3.411 | 3.713 | 0/10 |
| File range delete commit | 20,000 | 11.148 | 11.380 | 0.98× | 3.236 | 3.745 | 0/10 |
| File update and delete rollback | 20,000 | 2.882 | 2.589 | 1.11× | 2.888 | 3.200 | 10/10 |
| File key hits and misses | 20,000 | 2.711 | 2.871 | 0.94× | 4.315 | 4.657 | 10/10 |
| File secondary index | 20,000 | 2.858 | 3.032 | 0.94× | 4.057 | 4.145 | 10/10 |
| File primary key ranges | 20,000 | 2.430 | 2.574 | 0.94× | 2.991 | 3.210 | 10/10 |
| File aggregate | 20,000 | 2.947 | 2.967 | 0.99× | 7.174 | 7.294 | 10/10 |
| File numeric filter | 20,000 | 3.630 | 3.632 | 1.00× | 7.551 | 7.608 | 10/10 |
| File text filter | 20,000 | 4.081 | 4.327 | 0.94× | 9.914 | 9.911 | 10/10 |
| File group by | 20,000 | 3.587 | 3.963 | 0.91× | 16.441 | 16.651 | 10/10 |
| File inner join | 20,000 | 2.421 | 2.897 | 0.84× | 3.049 | 3.683 | 10/10 |
| File sort with limit | 20,000 | 3.367 | 3.818 | 0.88× | 6.134 | 6.845 | 9/10 |
| File top 3 per team | 20,000 | 3.071 | 3.528 | 0.87× | 9.507 | 10.026 | 10/10 |
| File filtered aggregate | 20,000 | 3.072 | 3.112 | 0.99× | 6.488 | 6.597 | 10/10 |
| File date bucketing | 20,000 | 2.892 | 3.041 | 0.95× | 5.057 | 5.148 | 10/10 |
| File json extraction | 20,000 | 3.418 | 3.385 | 1.01× | 6.577 | 6.623 | 10/10 |
| File reopen and key hit | 20,000 | 2.274 | 2.398 | 0.95× | 2.441 | 2.661 | 9/10 |
| Memory bulk insert | 100,000 | 31.835 | 31.855 | 1.00× | 57.061 | 56.508 | 10/10 |
| File bulk create | 100,000 | 43.613 | 43.562 | 1.00× | 58.115 | 58.098 | 10/10 |
| File bulk append | 100,000 | 15.925 | 16.597 | 0.96× | 6.898 | 7.439 | 0/10 |
| File small commits | 100,000 | 40.425 | 41.691 | 0.97× | 4.551 | 4.987 | 0/10 |
| File indexed update commit | 100,000 | 15.799 | 16.243 | 0.97× | 4.667 | 5.081 | 0/10 |
| File range delete commit | 100,000 | 15.136 | 16.192 | 0.93× | 4.692 | 5.117 | 0/10 |
| File update and delete rollback | 100,000 | 5.400 | 3.217 | 1.68× | 3.623 | 3.853 | 10/10 |
| File key hits and misses | 100,000 | 3.021 | 3.169 | 0.95× | 4.688 | 4.917 | 10/10 |
| File secondary index | 100,000 | 5.208 | 5.324 | 0.98× | 16.797 | 16.857 | 10/10 |
| File primary key ranges | 100,000 | 2.675 | 2.795 | 0.96× | 3.278 | 3.389 | 10/10 |
| File aggregate | 100,000 | 5.930 | 5.651 | 1.05× | 28.384 | 28.286 | 10/10 |
| File numeric filter | 100,000 | 9.160 | 8.840 | 1.04× | 31.097 | 31.196 | 10/10 |
| File text filter | 100,000 | 11.941 | 11.725 | 1.02× | 42.903 | 42.860 | 10/10 |
| File group by | 100,000 | 9.139 | 9.019 | 1.01× | 100.614 | 103.188 | 10/10 |
| File inner join | 100,000 | 2.576 | 2.756 | 0.93× | 3.336 | 3.516 | 10/10 |
| File sort with limit | 100,000 | 7.494 | 6.167 | 1.22× | 21.079 | 21.193 | 10/10 |
| File top 3 per team | 100,000 | 6.549 | 6.065 | 1.08× | 45.987 | 46.953 | 10/10 |
| File filtered aggregate | 100,000 | 7.158 | 6.226 | 1.15× | 32.053 | 30.394 | 10/10 |
| File date bucketing | 100,000 | 5.737 | 5.561 | 1.03× | 19.647 | 19.928 | 10/10 |
| File json extraction | 100,000 | 8.274 | 7.493 | 1.10× | 23.466 | 23.092 | 10/10 |
| File reopen and key hit | 100,000 | 2.491 | 2.559 | 0.97× | 2.725 | 2.815 | 10/10 |

## In-memory SQL time

Blood's median fell in 41 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.267 | 0.265 | 1.01× | 0.324 | 0.326 | 10/10 |
| Secondary index | 1,000 | 0.049 | 0.050 | 0.98× | 0.081 | 0.080 | 10/10 |
| Primary key ranges | 1,000 | 0.115 | 0.114 | 1.01× | 0.220 | 0.217 | 10/10 |
| Aggregate | 1,000 | 0.038 | 0.037 | 1.02× | 0.233 | 0.232 | 10/10 |
| Numeric filter | 1,000 | 0.060 | 0.061 | 1.00× | 0.254 | 0.247 | 10/10 |
| Text filter | 1,000 | 0.085 | 0.085 | 1.00× | 0.378 | 0.368 | 10/10 |
| Group by | 1,000 | 0.115 | 0.124 | 0.93× | 0.605 | 0.564 | 10/10 |
| Inner join | 1,000 | 0.135 | 0.136 | 0.99× | 0.280 | 0.279 | 10/10 |
| Sort with limit | 1,000 | 0.090 | 0.090 | 1.01× | 0.339 | 0.333 | 10/10 |
| Top 3 per team | 1,000 | 0.060 | 0.061 | 0.97× | 0.344 | 0.337 | 10/10 |
| Filtered aggregate | 1,000 | 0.046 | 0.048 | 0.95× | 0.175 | 0.172 | 10/10 |
| Date bucketing | 1,000 | 0.027 | 0.029 | 0.96× | 0.128 | 0.128 | 10/10 |
| JSON extraction | 1,000 | 0.033 | 0.032 | 1.02× | 0.202 | 0.202 | 10/10 |
| Bulk append | 1,000 | 0.052 | 0.055 | 0.96× | 0.140 | 0.140 | 10/10 |
| Small commits | 1,000 | 0.029 | 0.028 | 1.01× | 0.036 | 0.036 | 10/10 |
| Indexed update commit | 1,000 | 0.033 | 0.034 | 0.99× | 0.070 | 0.071 | 10/10 |
| Range delete commit | 1,000 | 0.021 | 0.029 | 0.74× | 0.041 | 0.045 | 10/10 |
| Update and delete rollback | 1,000 | 0.028 | 0.037 | 0.76× | 0.041 | 0.047 | 10/10 |
| Key hits and misses | 5,000 | 0.259 | 0.273 | 0.95× | 0.353 | 0.341 | 10/10 |
| Secondary index | 5,000 | 0.082 | 0.091 | 0.90× | 0.271 | 0.274 | 10/10 |
| Primary key ranges | 5,000 | 0.111 | 0.112 | 0.99× | 0.236 | 0.230 | 10/10 |
| Aggregate | 5,000 | 0.092 | 0.094 | 0.98× | 1.167 | 1.142 | 10/10 |
| Numeric filter | 5,000 | 0.173 | 0.174 | 0.99× | 1.228 | 1.205 | 10/10 |
| Text filter | 5,000 | 0.306 | 0.304 | 1.00× | 1.836 | 1.801 | 10/10 |
| Group by | 5,000 | 0.318 | 0.333 | 0.96× | 2.953 | 2.954 | 10/10 |
| Inner join | 5,000 | 0.133 | 0.133 | 1.00× | 0.300 | 0.291 | 10/10 |
| Sort with limit | 5,000 | 0.161 | 0.156 | 1.04× | 1.030 | 1.017 | 10/10 |
| Top 3 per team | 5,000 | 0.118 | 0.114 | 1.04× | 1.693 | 1.660 | 10/10 |
| Filtered aggregate | 5,000 | 0.096 | 0.097 | 0.99× | 0.855 | 0.837 | 10/10 |
| Date bucketing | 5,000 | 0.064 | 0.061 | 1.05× | 0.625 | 0.598 | 10/10 |
| JSON extraction | 5,000 | 0.103 | 0.104 | 0.99× | 1.014 | 0.989 | 10/10 |
| Bulk append | 5,000 | 0.044 | 0.044 | 1.01× | 0.178 | 0.173 | 10/10 |
| Small commits | 5,000 | 0.030 | 0.029 | 1.02× | 0.050 | 0.050 | 10/10 |
| Indexed update commit | 5,000 | 0.048 | 0.048 | 1.02× | 0.150 | 0.139 | 10/10 |
| Range delete commit | 5,000 | 0.026 | 0.028 | 0.90× | 0.081 | 0.075 | 10/10 |
| Update and delete rollback | 5,000 | 0.031 | 0.030 | 1.02× | 0.048 | 0.046 | 10/10 |
| Key hits and misses | 20,000 | 0.274 | 0.272 | 1.01× | 0.367 | 0.364 | 10/10 |
| Secondary index | 20,000 | 0.244 | 0.236 | 1.04× | 1.044 | 1.018 | 10/10 |
| Primary key ranges | 20,000 | 0.120 | 0.117 | 1.03× | 0.244 | 0.245 | 10/10 |
| Aggregate | 20,000 | 0.337 | 0.328 | 1.03× | 4.641 | 4.604 | 10/10 |
| Numeric filter | 20,000 | 0.660 | 0.648 | 1.02× | 4.932 | 4.862 | 10/10 |
| Text filter | 20,000 | 1.196 | 1.181 | 1.01× | 7.365 | 7.284 | 10/10 |
| Group by | 20,000 | 1.136 | 1.165 | 0.98× | 14.020 | 14.047 | 10/10 |
| Inner join | 20,000 | 0.144 | 0.139 | 1.04× | 0.310 | 0.304 | 10/10 |
| Sort with limit | 20,000 | 0.390 | 0.371 | 1.05× | 3.429 | 3.407 | 10/10 |
| Top 3 per team | 20,000 | 0.386 | 0.358 | 1.08× | 6.951 | 6.896 | 10/10 |
| Filtered aggregate | 20,000 | 0.340 | 0.336 | 1.01× | 3.920 | 3.876 | 10/10 |
| Date bucketing | 20,000 | 0.216 | 0.214 | 1.01× | 2.512 | 2.467 | 10/10 |
| JSON extraction | 20,000 | 0.403 | 0.390 | 1.03× | 4.059 | 4.007 | 10/10 |
| Bulk append | 20,000 | 0.049 | 0.051 | 0.95× | 0.282 | 0.274 | 10/10 |
| Small commits | 20,000 | 0.034 | 0.034 | 1.00× | 0.061 | 0.059 | 10/10 |
| Indexed update commit | 20,000 | 0.065 | 0.060 | 1.08× | 0.172 | 0.167 | 10/10 |
| Range delete commit | 20,000 | 0.046 | 0.044 | 1.06× | 0.112 | 0.107 | 10/10 |
| Update and delete rollback | 20,000 | 0.035 | 0.037 | 0.96× | 0.057 | 0.057 | 10/10 |
| Key hits and misses | 100,000 | 0.316 | 0.303 | 1.04× | 0.365 | 0.375 | 10/10 |
| Secondary index | 100,000 | 2.166 | 2.271 | 0.95× | 5.305 | 5.064 | 10/10 |
| Primary key ranges | 100,000 | 0.147 | 0.153 | 0.96× | 0.242 | 0.253 | 10/10 |
| Aggregate | 100,000 | 4.265 | 4.272 | 1.00× | 23.778 | 23.364 | 10/10 |
| Numeric filter | 100,000 | 5.765 | 5.703 | 1.01× | 24.968 | 24.564 | 10/10 |
| Text filter | 100,000 | 11.023 | 11.024 | 1.00× | 37.458 | 37.028 | 10/10 |
| Group by | 100,000 | 10.148 | 10.605 | 0.96× | 95.938 | 95.607 | 10/10 |
| Inner join | 100,000 | 0.159 | 0.153 | 1.03× | 0.303 | 0.299 | 10/10 |
| Sort with limit | 100,000 | 2.953 | 2.858 | 1.03× | 16.346 | 16.212 | 10/10 |
| Top 3 per team | 100,000 | 3.239 | 3.149 | 1.03× | 42.358 | 41.990 | 10/10 |
| Filtered aggregate | 100,000 | 3.287 | 3.574 | 0.92× | 26.192 | 26.337 | 10/10 |
| Date bucketing | 100,000 | 1.966 | 1.932 | 1.02× | 15.979 | 16.091 | 10/10 |
| JSON extraction | 100,000 | 2.411 | 2.395 | 1.01× | 20.528 | 20.392 | 10/10 |
| Bulk append | 100,000 | 0.371 | 0.346 | 1.07× | 0.642 | 0.626 | 10/10 |
| Small commits | 100,000 | 0.050 | 0.044 | 1.13× | 0.064 | 0.060 | 10/10 |
| Indexed update commit | 100,000 | 0.118 | 0.094 | 1.25× | 0.219 | 0.217 | 10/10 |
| Range delete commit | 100,000 | 0.136 | 0.121 | 1.13× | 0.146 | 0.151 | 10/10 |
| Update and delete rollback | 100,000 | 0.051 | 0.048 | 1.07× | 0.069 | 0.070 | 10/10 |
