# Blood performance across revisions

Earlier build `d6acbda205e1489e8417c089d5a8c1301fb5a38f` and current build `49330a482b7b37bcd42e75beaf8453ddb56331c5`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 70 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.080 | 2.151 | 0.97× | 2.222 | 2.323 | 9/10 |
| Memory bulk insert | 1,000 | 2.257 | 2.467 | 0.91× | 2.806 | 2.899 | 10/10 |
| File bulk create | 1,000 | 10.607 | 10.538 | 1.01× | 3.406 | 3.456 | 0/10 |
| File bulk append | 1,000 | 10.536 | 9.860 | 1.07× | 3.343 | 3.088 | 0/10 |
| File small commits | 1,000 | 34.063 | 34.064 | 1.00× | 4.312 | 4.493 | 0/10 |
| File indexed update commit | 1,000 | 10.205 | 10.540 | 0.97× | 3.287 | 3.128 | 0/10 |
| File range delete commit | 1,000 | 10.115 | 10.431 | 0.97× | 2.852 | 3.000 | 0/10 |
| File update and delete rollback | 1,000 | 2.949 | 2.371 | 1.24× | 3.005 | 2.834 | 10/10 |
| File key hits and misses | 1,000 | 3.010 | 2.841 | 1.06× | 4.840 | 4.320 | 10/10 |
| File secondary index | 1,000 | 2.546 | 2.410 | 1.06× | 2.928 | 2.748 | 10/10 |
| File primary key ranges | 1,000 | 2.714 | 2.433 | 1.12× | 3.149 | 3.052 | 10/10 |
| File aggregate | 1,000 | 3.134 | 2.470 | 1.27× | 3.468 | 2.777 | 10/10 |
| File numeric filter | 1,000 | 2.546 | 2.458 | 1.04× | 2.872 | 2.854 | 10/10 |
| File text filter | 1,000 | 2.524 | 2.491 | 1.01× | 3.037 | 2.964 | 10/10 |
| File group by | 1,000 | 2.522 | 2.558 | 0.99× | 3.241 | 3.211 | 10/10 |
| File inner join | 1,000 | 2.604 | 2.533 | 1.03× | 3.350 | 3.272 | 10/10 |
| File sort with limit | 1,000 | 2.904 | 2.482 | 1.17× | 3.599 | 2.981 | 10/10 |
| File top 3 per team | 1,000 | 2.995 | 2.437 | 1.23× | 3.716 | 2.928 | 10/10 |
| File filtered aggregate | 1,000 | 2.610 | 2.431 | 1.07× | 2.921 | 2.721 | 10/10 |
| File date bucketing | 1,000 | 2.459 | 2.430 | 1.01× | 2.746 | 2.727 | 10/10 |
| File json extraction | 1,000 | 2.749 | 2.748 | 1.00× | 3.000 | 3.188 | 10/10 |
| File reopen and key hit | 1,000 | 2.393 | 2.336 | 1.02× | 2.572 | 2.539 | 9/10 |
| Memory bulk insert | 5,000 | 3.948 | 3.628 | 1.09× | 4.958 | 4.780 | 10/10 |
| File bulk create | 5,000 | 11.510 | 11.370 | 1.01× | 5.694 | 5.220 | 0/10 |
| File bulk append | 5,000 | 11.006 | 10.223 | 1.08× | 3.521 | 3.451 | 0/10 |
| File small commits | 5,000 | 33.381 | 33.173 | 1.01× | 4.422 | 4.693 | 0/10 |
| File indexed update commit | 5,000 | 10.743 | 10.596 | 1.01× | 3.411 | 3.315 | 0/10 |
| File range delete commit | 5,000 | 10.825 | 10.429 | 1.04× | 3.162 | 3.086 | 0/10 |
| File update and delete rollback | 5,000 | 2.654 | 2.386 | 1.11× | 2.880 | 2.879 | 10/10 |
| File key hits and misses | 5,000 | 4.363 | 2.739 | 1.59× | 5.810 | 4.532 | 10/10 |
| File secondary index | 5,000 | 3.817 | 2.606 | 1.47× | 4.310 | 3.193 | 10/10 |
| File primary key ranges | 5,000 | 3.883 | 2.505 | 1.55× | 4.185 | 3.204 | 10/10 |
| File aggregate | 5,000 | 3.477 | 2.605 | 1.33× | 5.012 | 3.865 | 10/10 |
| File numeric filter | 5,000 | 3.252 | 2.864 | 1.14× | 4.205 | 4.021 | 10/10 |
| File text filter | 5,000 | 2.988 | 2.997 | 1.00× | 4.865 | 4.805 | 9/10 |
| File group by | 5,000 | 3.051 | 2.943 | 1.04× | 5.920 | 5.966 | 10/10 |
| File inner join | 5,000 | 2.888 | 2.981 | 0.97× | 3.249 | 3.634 | 10/10 |
| File sort with limit | 5,000 | 2.926 | 3.057 | 0.96× | 4.045 | 4.081 | 10/10 |
| File top 3 per team | 5,000 | 3.037 | 2.939 | 1.03× | 4.280 | 4.712 | 10/10 |
| File filtered aggregate | 5,000 | 2.818 | 2.709 | 1.04× | 3.533 | 3.553 | 10/10 |
| File date bucketing | 5,000 | 2.789 | 2.587 | 1.08× | 3.899 | 3.251 | 10/10 |
| File json extraction | 5,000 | 3.528 | 2.661 | 1.33× | 3.764 | 3.660 | 10/10 |
| File reopen and key hit | 5,000 | 2.307 | 2.296 | 1.00× | 2.527 | 2.551 | 10/10 |
| Memory bulk insert | 20,000 | 8.690 | 7.816 | 1.11× | 13.049 | 12.092 | 10/10 |
| File bulk create | 20,000 | 18.438 | 16.606 | 1.11× | 13.664 | 12.723 | 0/10 |
| File bulk append | 20,000 | 12.055 | 11.610 | 1.04× | 4.521 | 4.498 | 0/10 |
| File small commits | 20,000 | 34.129 | 34.878 | 0.98× | 4.833 | 4.560 | 0/10 |
| File indexed update commit | 20,000 | 12.621 | 11.613 | 1.09× | 4.920 | 3.713 | 0/10 |
| File range delete commit | 20,000 | 12.304 | 11.380 | 1.08× | 4.131 | 3.745 | 0/10 |
| File update and delete rollback | 20,000 | 3.758 | 2.589 | 1.45× | 3.951 | 3.200 | 10/10 |
| File key hits and misses | 20,000 | 2.938 | 2.871 | 1.02× | 4.418 | 4.657 | 10/10 |
| File secondary index | 20,000 | 4.067 | 3.032 | 1.34× | 4.674 | 4.145 | 10/10 |
| File primary key ranges | 20,000 | 2.816 | 2.574 | 1.09× | 3.136 | 3.210 | 10/10 |
| File aggregate | 20,000 | 3.230 | 2.967 | 1.09× | 7.440 | 7.294 | 10/10 |
| File numeric filter | 20,000 | 3.985 | 3.632 | 1.10× | 7.736 | 7.608 | 10/10 |
| File text filter | 20,000 | 4.474 | 4.327 | 1.03× | 10.030 | 9.911 | 10/10 |
| File group by | 20,000 | 3.841 | 3.963 | 0.97× | 16.521 | 16.651 | 10/10 |
| File inner join | 20,000 | 2.617 | 2.897 | 0.90× | 3.209 | 3.683 | 10/10 |
| File sort with limit | 20,000 | 3.437 | 3.818 | 0.90× | 6.244 | 6.845 | 9/10 |
| File top 3 per team | 20,000 | 3.460 | 3.528 | 0.98× | 10.343 | 10.026 | 10/10 |
| File filtered aggregate | 20,000 | 3.340 | 3.112 | 1.07× | 6.664 | 6.597 | 10/10 |
| File date bucketing | 20,000 | 3.405 | 3.041 | 1.12× | 5.436 | 5.148 | 10/10 |
| File json extraction | 20,000 | 4.061 | 3.385 | 1.20× | 7.119 | 6.623 | 10/10 |
| File reopen and key hit | 20,000 | 2.366 | 2.398 | 0.99× | 2.598 | 2.661 | 9/10 |
| Memory bulk insert | 100,000 | 34.322 | 31.855 | 1.08× | 59.930 | 56.508 | 10/10 |
| File bulk create | 100,000 | 45.378 | 43.562 | 1.04× | 58.672 | 58.098 | 10/10 |
| File bulk append | 100,000 | 17.398 | 16.597 | 1.05× | 7.136 | 7.439 | 0/10 |
| File small commits | 100,000 | 46.372 | 41.691 | 1.11× | 5.082 | 4.987 | 0/10 |
| File indexed update commit | 100,000 | 16.690 | 16.243 | 1.03× | 4.972 | 5.081 | 0/10 |
| File range delete commit | 100,000 | 16.927 | 16.192 | 1.05× | 4.844 | 5.117 | 0/10 |
| File update and delete rollback | 100,000 | 7.308 | 3.217 | 2.27× | 4.185 | 3.853 | 10/10 |
| File key hits and misses | 100,000 | 3.189 | 3.169 | 1.01× | 4.742 | 4.917 | 10/10 |
| File secondary index | 100,000 | 9.061 | 5.324 | 1.70× | 17.007 | 16.857 | 10/10 |
| File primary key ranges | 100,000 | 3.222 | 2.795 | 1.15× | 3.604 | 3.389 | 10/10 |
| File aggregate | 100,000 | 6.868 | 5.651 | 1.22× | 28.644 | 28.286 | 10/10 |
| File numeric filter | 100,000 | 11.209 | 8.840 | 1.27× | 32.461 | 31.196 | 10/10 |
| File text filter | 100,000 | 13.617 | 11.725 | 1.16× | 43.977 | 42.860 | 10/10 |
| File group by | 100,000 | 10.306 | 9.019 | 1.14× | 101.296 | 103.188 | 10/10 |
| File inner join | 100,000 | 3.422 | 2.756 | 1.24× | 4.041 | 3.516 | 10/10 |
| File sort with limit | 100,000 | 8.920 | 6.167 | 1.45× | 22.686 | 21.193 | 10/10 |
| File top 3 per team | 100,000 | 8.096 | 6.065 | 1.33× | 46.560 | 46.953 | 10/10 |
| File filtered aggregate | 100,000 | 8.308 | 6.226 | 1.33× | 31.249 | 30.394 | 10/10 |
| File date bucketing | 100,000 | 7.954 | 5.561 | 1.43× | 21.010 | 19.928 | 10/10 |
| File json extraction | 100,000 | 9.826 | 7.493 | 1.31× | 24.348 | 23.092 | 10/10 |
| File reopen and key hit | 100,000 | 2.565 | 2.559 | 1.00× | 2.931 | 2.815 | 10/10 |

## In-memory SQL time

Blood's median fell in 62 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.287 | 0.265 | 1.09× | 0.326 | 0.326 | 10/10 |
| Secondary index | 1,000 | 0.054 | 0.050 | 1.08× | 0.082 | 0.080 | 10/10 |
| Primary key ranges | 1,000 | 0.115 | 0.114 | 1.01× | 0.217 | 0.217 | 10/10 |
| Aggregate | 1,000 | 0.039 | 0.037 | 1.07× | 0.230 | 0.232 | 10/10 |
| Numeric filter | 1,000 | 0.060 | 0.061 | 0.99× | 0.248 | 0.247 | 10/10 |
| Text filter | 1,000 | 0.086 | 0.085 | 1.02× | 0.373 | 0.368 | 10/10 |
| Group by | 1,000 | 0.115 | 0.124 | 0.93× | 0.584 | 0.564 | 10/10 |
| Inner join | 1,000 | 0.137 | 0.136 | 1.01× | 0.281 | 0.279 | 10/10 |
| Sort with limit | 1,000 | 0.091 | 0.090 | 1.01× | 0.332 | 0.333 | 10/10 |
| Top 3 per team | 1,000 | 0.071 | 0.061 | 1.16× | 0.390 | 0.337 | 10/10 |
| Filtered aggregate | 1,000 | 0.053 | 0.048 | 1.10× | 0.194 | 0.172 | 10/10 |
| Date bucketing | 1,000 | 0.027 | 0.029 | 0.96× | 0.130 | 0.128 | 10/10 |
| JSON extraction | 1,000 | 0.035 | 0.032 | 1.08× | 0.206 | 0.202 | 10/10 |
| Bulk append | 1,000 | 0.055 | 0.055 | 1.01× | 0.141 | 0.140 | 10/10 |
| Small commits | 1,000 | 0.030 | 0.028 | 1.04× | 0.037 | 0.036 | 10/10 |
| Indexed update commit | 1,000 | 0.035 | 0.034 | 1.06× | 0.071 | 0.071 | 10/10 |
| Range delete commit | 1,000 | 0.026 | 0.029 | 0.91× | 0.043 | 0.045 | 10/10 |
| Update and delete rollback | 1,000 | 0.030 | 0.037 | 0.82× | 0.042 | 0.047 | 10/10 |
| Key hits and misses | 5,000 | 0.288 | 0.273 | 1.05× | 0.355 | 0.341 | 10/10 |
| Secondary index | 5,000 | 0.093 | 0.091 | 1.02× | 0.277 | 0.274 | 10/10 |
| Primary key ranges | 5,000 | 0.122 | 0.112 | 1.09× | 0.233 | 0.230 | 10/10 |
| Aggregate | 5,000 | 0.099 | 0.094 | 1.06× | 1.169 | 1.142 | 10/10 |
| Numeric filter | 5,000 | 0.183 | 0.174 | 1.05× | 1.238 | 1.205 | 10/10 |
| Text filter | 5,000 | 0.303 | 0.304 | 1.00× | 1.853 | 1.801 | 10/10 |
| Group by | 5,000 | 0.311 | 0.333 | 0.94× | 3.010 | 2.954 | 10/10 |
| Inner join | 5,000 | 0.136 | 0.133 | 1.02× | 0.296 | 0.291 | 10/10 |
| Sort with limit | 5,000 | 0.186 | 0.156 | 1.20× | 1.101 | 1.017 | 10/10 |
| Top 3 per team | 5,000 | 0.123 | 0.114 | 1.08× | 1.709 | 1.660 | 10/10 |
| Filtered aggregate | 5,000 | 0.104 | 0.097 | 1.08× | 0.873 | 0.837 | 10/10 |
| Date bucketing | 5,000 | 0.068 | 0.061 | 1.11× | 0.617 | 0.598 | 10/10 |
| JSON extraction | 5,000 | 0.109 | 0.104 | 1.05× | 1.014 | 0.989 | 10/10 |
| Bulk append | 5,000 | 0.049 | 0.044 | 1.12× | 0.183 | 0.173 | 10/10 |
| Small commits | 5,000 | 0.032 | 0.029 | 1.11× | 0.048 | 0.050 | 10/10 |
| Indexed update commit | 5,000 | 0.055 | 0.048 | 1.16× | 0.145 | 0.139 | 10/10 |
| Range delete commit | 5,000 | 0.040 | 0.028 | 1.40× | 0.083 | 0.075 | 10/10 |
| Update and delete rollback | 5,000 | 0.038 | 0.030 | 1.26× | 0.052 | 0.046 | 10/10 |
| Key hits and misses | 20,000 | 0.313 | 0.272 | 1.15× | 0.366 | 0.364 | 10/10 |
| Secondary index | 20,000 | 0.256 | 0.236 | 1.09× | 1.046 | 1.018 | 10/10 |
| Primary key ranges | 20,000 | 0.117 | 0.117 | 1.00× | 0.247 | 0.245 | 10/10 |
| Aggregate | 20,000 | 0.339 | 0.328 | 1.03× | 4.761 | 4.604 | 10/10 |
| Numeric filter | 20,000 | 0.664 | 0.648 | 1.03× | 4.922 | 4.862 | 10/10 |
| Text filter | 20,000 | 1.203 | 1.181 | 1.02× | 7.375 | 7.284 | 10/10 |
| Group by | 20,000 | 1.220 | 1.165 | 1.05× | 14.280 | 14.047 | 10/10 |
| Inner join | 20,000 | 0.137 | 0.139 | 0.99× | 0.312 | 0.304 | 10/10 |
| Sort with limit | 20,000 | 0.392 | 0.371 | 1.06× | 3.451 | 3.407 | 10/10 |
| Top 3 per team | 20,000 | 0.414 | 0.358 | 1.15× | 7.077 | 6.896 | 10/10 |
| Filtered aggregate | 20,000 | 0.348 | 0.336 | 1.04× | 3.857 | 3.876 | 10/10 |
| Date bucketing | 20,000 | 0.225 | 0.214 | 1.05× | 2.490 | 2.467 | 10/10 |
| JSON extraction | 20,000 | 0.400 | 0.390 | 1.03× | 4.034 | 4.007 | 10/10 |
| Bulk append | 20,000 | 0.057 | 0.051 | 1.12× | 0.296 | 0.274 | 10/10 |
| Small commits | 20,000 | 0.033 | 0.034 | 0.98× | 0.062 | 0.059 | 10/10 |
| Indexed update commit | 20,000 | 0.067 | 0.060 | 1.11× | 0.173 | 0.167 | 10/10 |
| Range delete commit | 20,000 | 0.049 | 0.044 | 1.12× | 0.113 | 0.107 | 10/10 |
| Update and delete rollback | 20,000 | 0.039 | 0.037 | 1.06× | 0.059 | 0.057 | 10/10 |
| Key hits and misses | 100,000 | 0.360 | 0.303 | 1.19× | 0.375 | 0.375 | 10/10 |
| Secondary index | 100,000 | 2.685 | 2.271 | 1.18× | 5.362 | 5.064 | 10/10 |
| Primary key ranges | 100,000 | 0.146 | 0.153 | 0.95× | 0.235 | 0.253 | 10/10 |
| Aggregate | 100,000 | 4.574 | 4.272 | 1.07× | 23.577 | 23.364 | 10/10 |
| Numeric filter | 100,000 | 6.312 | 5.703 | 1.11× | 24.927 | 24.564 | 10/10 |
| Text filter | 100,000 | 11.459 | 11.024 | 1.04× | 37.027 | 37.028 | 10/10 |
| Group by | 100,000 | 11.936 | 10.605 | 1.13× | 96.184 | 95.607 | 10/10 |
| Inner join | 100,000 | 0.154 | 0.153 | 1.00× | 0.301 | 0.299 | 10/10 |
| Sort with limit | 100,000 | 3.074 | 2.858 | 1.08× | 16.254 | 16.212 | 10/10 |
| Top 3 per team | 100,000 | 3.391 | 3.149 | 1.08× | 41.966 | 41.990 | 10/10 |
| Filtered aggregate | 100,000 | 3.985 | 3.574 | 1.11× | 26.461 | 26.337 | 10/10 |
| Date bucketing | 100,000 | 2.322 | 1.932 | 1.20× | 16.674 | 16.091 | 10/10 |
| JSON extraction | 100,000 | 2.702 | 2.395 | 1.13× | 20.748 | 20.392 | 10/10 |
| Bulk append | 100,000 | 0.400 | 0.346 | 1.16× | 0.658 | 0.626 | 10/10 |
| Small commits | 100,000 | 0.045 | 0.044 | 1.02× | 0.063 | 0.060 | 10/10 |
| Indexed update commit | 100,000 | 0.104 | 0.094 | 1.11× | 0.212 | 0.217 | 10/10 |
| Range delete commit | 100,000 | 0.133 | 0.121 | 1.10× | 0.146 | 0.151 | 10/10 |
| Update and delete rollback | 100,000 | 0.054 | 0.048 | 1.14× | 0.069 | 0.070 | 10/10 |
