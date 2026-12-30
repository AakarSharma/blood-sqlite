# Blood performance across revisions

Earlier build `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current build `49330a482b7b37bcd42e75beaf8453ddb56331c5`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 72 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 1.955 | 2.151 | 0.91× | 2.113 | 2.323 | 9/10 |
| Memory bulk insert | 1,000 | 2.666 | 2.467 | 1.08× | 2.720 | 2.899 | 10/10 |
| File bulk create | 1,000 | 10.730 | 10.538 | 1.02× | 3.164 | 3.456 | 0/10 |
| File bulk append | 1,000 | 9.695 | 9.860 | 0.98× | 2.911 | 3.088 | 0/10 |
| File small commits | 1,000 | 34.690 | 34.064 | 1.02× | 4.165 | 4.493 | 0/10 |
| File indexed update commit | 1,000 | 10.047 | 10.540 | 0.95× | 2.818 | 3.128 | 0/10 |
| File range delete commit | 1,000 | 9.728 | 10.431 | 0.93× | 2.734 | 3.000 | 0/10 |
| File update and delete rollback | 1,000 | 2.320 | 2.371 | 0.98× | 2.580 | 2.834 | 10/10 |
| File key hits and misses | 1,000 | 2.653 | 2.841 | 0.93× | 4.068 | 4.320 | 10/10 |
| File secondary index | 1,000 | 2.249 | 2.410 | 0.93× | 2.577 | 2.748 | 10/10 |
| File primary key ranges | 1,000 | 2.447 | 2.433 | 1.01× | 2.806 | 3.052 | 10/10 |
| File aggregate | 1,000 | 2.547 | 2.470 | 1.03× | 2.564 | 2.777 | 10/10 |
| File numeric filter | 1,000 | 2.713 | 2.458 | 1.10× | 2.935 | 2.854 | 10/10 |
| File text filter | 1,000 | 3.469 | 2.491 | 1.39× | 3.277 | 2.964 | 10/10 |
| File group by | 1,000 | 2.989 | 2.558 | 1.17× | 3.427 | 3.211 | 10/10 |
| File inner join | 1,000 | 3.102 | 2.533 | 1.22× | 3.603 | 3.272 | 10/10 |
| File sort with limit | 1,000 | 2.624 | 2.482 | 1.06× | 2.786 | 2.981 | 10/10 |
| File top 3 per team | 1,000 | 2.705 | 2.437 | 1.11× | 2.764 | 2.928 | 10/10 |
| File filtered aggregate | 1,000 | 2.413 | 2.431 | 0.99× | 2.614 | 2.721 | 10/10 |
| File date bucketing | 1,000 | 2.496 | 2.430 | 1.03× | 2.496 | 2.727 | 10/10 |
| File json extraction | 1,000 | 3.440 | 2.748 | 1.25× | 3.190 | 3.188 | 10/10 |
| File reopen and key hit | 1,000 | 2.166 | 2.336 | 0.93× | 2.324 | 2.539 | 9/10 |
| Memory bulk insert | 5,000 | 5.383 | 3.628 | 1.48× | 4.593 | 4.780 | 10/10 |
| File bulk create | 5,000 | 13.348 | 11.370 | 1.17× | 4.959 | 5.220 | 0/10 |
| File bulk append | 5,000 | 10.805 | 10.223 | 1.06× | 3.112 | 3.451 | 0/10 |
| File small commits | 5,000 | 33.420 | 33.173 | 1.01× | 3.944 | 4.693 | 0/10 |
| File indexed update commit | 5,000 | 10.925 | 10.596 | 1.03× | 2.947 | 3.315 | 0/10 |
| File range delete commit | 5,000 | 11.301 | 10.429 | 1.08× | 2.803 | 3.086 | 0/10 |
| File update and delete rollback | 5,000 | 2.892 | 2.386 | 1.21× | 2.690 | 2.879 | 10/10 |
| File key hits and misses | 5,000 | 2.685 | 2.739 | 0.98× | 4.120 | 4.532 | 10/10 |
| File secondary index | 5,000 | 2.632 | 2.606 | 1.01× | 2.903 | 3.193 | 10/10 |
| File primary key ranges | 5,000 | 2.543 | 2.505 | 1.01× | 2.863 | 3.204 | 10/10 |
| File aggregate | 5,000 | 4.306 | 2.605 | 1.65× | 3.501 | 3.865 | 10/10 |
| File numeric filter | 5,000 | 4.948 | 2.864 | 1.73× | 3.619 | 4.021 | 10/10 |
| File text filter | 5,000 | 6.434 | 2.997 | 2.15× | 4.233 | 4.805 | 9/10 |
| File group by | 5,000 | 4.388 | 2.943 | 1.49× | 5.231 | 5.966 | 10/10 |
| File inner join | 5,000 | 2.607 | 2.981 | 0.87× | 2.972 | 3.634 | 10/10 |
| File sort with limit | 5,000 | 3.461 | 3.057 | 1.13× | 3.441 | 4.081 | 10/10 |
| File top 3 per team | 5,000 | 4.910 | 2.939 | 1.67× | 4.038 | 4.712 | 10/10 |
| File filtered aggregate | 5,000 | 3.326 | 2.709 | 1.23× | 3.262 | 3.553 | 10/10 |
| File date bucketing | 5,000 | 3.633 | 2.587 | 1.40× | 3.022 | 3.251 | 10/10 |
| File json extraction | 5,000 | 4.433 | 2.661 | 1.67× | 3.333 | 3.660 | 10/10 |
| File reopen and key hit | 5,000 | 2.138 | 2.296 | 0.93× | 2.308 | 2.551 | 10/10 |
| Memory bulk insert | 20,000 | 16.307 | 7.816 | 2.09× | 11.877 | 12.092 | 10/10 |
| File bulk create | 20,000 | 24.870 | 16.606 | 1.50× | 12.410 | 12.723 | 0/10 |
| File bulk append | 20,000 | 14.948 | 11.610 | 1.29× | 3.887 | 4.498 | 0/10 |
| File small commits | 20,000 | 41.055 | 34.878 | 1.18× | 4.716 | 4.560 | 0/10 |
| File indexed update commit | 20,000 | 14.828 | 11.613 | 1.28× | 3.924 | 3.713 | 0/10 |
| File range delete commit | 20,000 | 16.096 | 11.380 | 1.41× | 4.402 | 3.745 | 0/10 |
| File update and delete rollback | 20,000 | 6.470 | 2.589 | 2.50× | 4.275 | 3.200 | 10/10 |
| File key hits and misses | 20,000 | 3.739 | 2.871 | 1.30× | 5.222 | 4.657 | 10/10 |
| File secondary index | 20,000 | 5.562 | 3.032 | 1.83× | 5.349 | 4.145 | 10/10 |
| File primary key ranges | 20,000 | 3.510 | 2.574 | 1.36× | 3.738 | 3.210 | 10/10 |
| File aggregate | 20,000 | 13.003 | 2.967 | 4.38× | 8.528 | 7.294 | 10/10 |
| File numeric filter | 20,000 | 15.938 | 3.632 | 4.39× | 8.944 | 7.608 | 10/10 |
| File text filter | 20,000 | 20.974 | 4.327 | 4.85× | 10.680 | 9.911 | 10/10 |
| File group by | 20,000 | 11.834 | 3.963 | 2.99× | 16.906 | 16.651 | 10/10 |
| File inner join | 20,000 | 2.956 | 2.897 | 1.02× | 3.295 | 3.683 | 10/10 |
| File sort with limit | 20,000 | 7.601 | 3.818 | 1.99× | 6.519 | 6.845 | 9/10 |
| File top 3 per team | 20,000 | 14.796 | 3.528 | 4.19× | 9.631 | 10.026 | 10/10 |
| File filtered aggregate | 20,000 | 7.059 | 3.112 | 2.27× | 6.420 | 6.597 | 10/10 |
| File date bucketing | 20,000 | 8.646 | 3.041 | 2.84× | 5.284 | 5.148 | 10/10 |
| File json extraction | 20,000 | 11.960 | 3.385 | 3.53× | 6.606 | 6.623 | 10/10 |
| File reopen and key hit | 20,000 | 2.320 | 2.398 | 0.97× | 2.459 | 2.661 | 9/10 |
| Memory bulk insert | 100,000 | 79.838 | 31.855 | 2.51× | 55.874 | 56.508 | 10/10 |
| File bulk create | 100,000 | 91.734 | 43.562 | 2.11× | 57.335 | 58.098 | 10/10 |
| File bulk append | 100,000 | 36.901 | 16.597 | 2.22× | 6.711 | 7.439 | 0/10 |
| File small commits | 100,000 | 77.062 | 41.691 | 1.85× | 4.727 | 4.987 | 0/10 |
| File indexed update commit | 100,000 | 36.618 | 16.243 | 2.25× | 4.955 | 5.081 | 0/10 |
| File range delete commit | 100,000 | 38.196 | 16.192 | 2.36× | 5.107 | 5.117 | 0/10 |
| File update and delete rollback | 100,000 | 24.055 | 3.217 | 7.48× | 3.946 | 3.853 | 10/10 |
| File key hits and misses | 100,000 | 3.621 | 3.169 | 1.14× | 5.158 | 4.917 | 10/10 |
| File secondary index | 100,000 | 13.526 | 5.324 | 2.54× | 17.245 | 16.857 | 10/10 |
| File primary key ranges | 100,000 | 3.779 | 2.795 | 1.35× | 3.752 | 3.389 | 10/10 |
| File aggregate | 100,000 | 64.261 | 5.651 | 11.37× | 29.034 | 28.286 | 10/10 |
| File numeric filter | 100,000 | 69.079 | 8.840 | 7.81× | 31.143 | 31.196 | 10/10 |
| File text filter | 100,000 | 111.016 | 11.725 | 9.47× | 42.714 | 42.860 | 10/10 |
| File group by | 100,000 | 58.593 | 9.019 | 6.50× | 101.068 | 103.188 | 10/10 |
| File inner join | 100,000 | 3.456 | 2.756 | 1.25× | 3.399 | 3.516 | 10/10 |
| File sort with limit | 100,000 | 31.715 | 6.167 | 5.14× | 21.488 | 21.193 | 10/10 |
| File top 3 per team | 100,000 | 107.410 | 6.065 | 17.71× | 46.097 | 46.953 | 10/10 |
| File filtered aggregate | 100,000 | 36.392 | 6.226 | 5.85× | 31.377 | 30.394 | 10/10 |
| File date bucketing | 100,000 | 42.974 | 5.561 | 7.73× | 21.154 | 19.928 | 10/10 |
| File json extraction | 100,000 | 58.738 | 7.493 | 7.84× | 23.883 | 23.092 | 10/10 |
| File reopen and key hit | 100,000 | 3.140 | 2.559 | 1.23× | 3.035 | 2.815 | 10/10 |

## In-memory SQL time

Blood's median fell in 71 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.319 | 0.265 | 1.21× | 0.325 | 0.326 | 10/10 |
| Secondary index | 1,000 | 0.063 | 0.050 | 1.25× | 0.079 | 0.080 | 10/10 |
| Primary key ranges | 1,000 | 0.218 | 0.114 | 1.90× | 0.218 | 0.217 | 10/10 |
| Aggregate | 1,000 | 0.303 | 0.037 | 8.22× | 0.227 | 0.232 | 10/10 |
| Numeric filter | 1,000 | 0.451 | 0.061 | 7.44× | 0.247 | 0.247 | 10/10 |
| Text filter | 1,000 | 0.733 | 0.085 | 8.64× | 0.367 | 0.368 | 10/10 |
| Group by | 1,000 | 0.362 | 0.124 | 2.93× | 0.582 | 0.564 | 10/10 |
| Inner join | 1,000 | 0.315 | 0.136 | 2.31× | 0.281 | 0.279 | 10/10 |
| Sort with limit | 1,000 | 0.284 | 0.090 | 3.16× | 0.337 | 0.333 | 10/10 |
| Top 3 per team | 1,000 | 0.375 | 0.061 | 6.10× | 0.339 | 0.337 | 10/10 |
| Filtered aggregate | 1,000 | 0.122 | 0.048 | 2.55× | 0.174 | 0.172 | 10/10 |
| Date bucketing | 1,000 | 0.180 | 0.029 | 6.30× | 0.128 | 0.128 | 10/10 |
| JSON extraction | 1,000 | 0.330 | 0.032 | 10.18× | 0.200 | 0.202 | 10/10 |
| Bulk append | 1,000 | 0.139 | 0.055 | 2.55× | 0.140 | 0.140 | 10/10 |
| Small commits | 1,000 | 0.030 | 0.028 | 1.07× | 0.036 | 0.036 | 10/10 |
| Indexed update commit | 1,000 | 0.040 | 0.034 | 1.20× | 0.072 | 0.071 | 10/10 |
| Range delete commit | 1,000 | 0.028 | 0.029 | 0.96× | 0.041 | 0.045 | 10/10 |
| Update and delete rollback | 1,000 | 0.043 | 0.037 | 1.17× | 0.041 | 0.047 | 10/10 |
| Key hits and misses | 5,000 | 0.339 | 0.273 | 1.24× | 0.347 | 0.341 | 10/10 |
| Secondary index | 5,000 | 0.183 | 0.091 | 2.00× | 0.264 | 0.274 | 10/10 |
| Primary key ranges | 5,000 | 0.238 | 0.112 | 2.12× | 0.226 | 0.230 | 10/10 |
| Aggregate | 5,000 | 1.638 | 0.094 | 17.43× | 1.230 | 1.142 | 10/10 |
| Numeric filter | 5,000 | 2.259 | 0.174 | 13.00× | 1.220 | 1.205 | 10/10 |
| Text filter | 5,000 | 3.968 | 0.304 | 13.04× | 1.867 | 1.801 | 10/10 |
| Group by | 5,000 | 1.723 | 0.333 | 5.17× | 2.958 | 2.954 | 10/10 |
| Inner join | 5,000 | 0.331 | 0.133 | 2.48× | 0.297 | 0.291 | 10/10 |
| Sort with limit | 5,000 | 0.734 | 0.156 | 4.72× | 1.044 | 1.017 | 10/10 |
| Top 3 per team | 5,000 | 2.121 | 0.114 | 18.67× | 1.696 | 1.660 | 10/10 |
| Filtered aggregate | 5,000 | 0.543 | 0.097 | 5.61× | 0.859 | 0.837 | 10/10 |
| Date bucketing | 5,000 | 0.908 | 0.061 | 14.88× | 0.616 | 0.598 | 10/10 |
| JSON extraction | 5,000 | 1.793 | 0.104 | 17.22× | 1.029 | 0.989 | 10/10 |
| Bulk append | 5,000 | 0.196 | 0.044 | 4.46× | 0.199 | 0.173 | 10/10 |
| Small commits | 5,000 | 0.078 | 0.029 | 2.69× | 0.055 | 0.050 | 10/10 |
| Indexed update commit | 5,000 | 0.097 | 0.048 | 2.04× | 0.159 | 0.139 | 10/10 |
| Range delete commit | 5,000 | 0.074 | 0.028 | 2.63× | 0.087 | 0.075 | 10/10 |
| Update and delete rollback | 5,000 | 0.096 | 0.030 | 3.18× | 0.055 | 0.046 | 10/10 |
| Key hits and misses | 20,000 | 0.440 | 0.272 | 1.62× | 0.366 | 0.364 | 10/10 |
| Secondary index | 20,000 | 0.747 | 0.236 | 3.17× | 1.042 | 1.018 | 10/10 |
| Primary key ranges | 20,000 | 0.246 | 0.117 | 2.11× | 0.247 | 0.245 | 10/10 |
| Aggregate | 20,000 | 6.396 | 0.328 | 19.50× | 4.625 | 4.604 | 10/10 |
| Numeric filter | 20,000 | 9.140 | 0.648 | 14.11× | 4.894 | 4.862 | 10/10 |
| Text filter | 20,000 | 15.806 | 1.181 | 13.38× | 7.394 | 7.284 | 10/10 |
| Group by | 20,000 | 6.722 | 1.165 | 5.77× | 13.938 | 14.047 | 10/10 |
| Inner join | 20,000 | 0.345 | 0.139 | 2.49× | 0.306 | 0.304 | 10/10 |
| Sort with limit | 20,000 | 2.308 | 0.371 | 6.22× | 3.485 | 3.407 | 10/10 |
| Top 3 per team | 20,000 | 9.272 | 0.358 | 25.87× | 6.944 | 6.896 | 10/10 |
| Filtered aggregate | 20,000 | 2.185 | 0.336 | 6.50× | 4.069 | 3.876 | 10/10 |
| Date bucketing | 20,000 | 3.660 | 0.214 | 17.08× | 2.525 | 2.467 | 10/10 |
| JSON extraction | 20,000 | 6.905 | 0.390 | 17.72× | 4.037 | 4.007 | 10/10 |
| Bulk append | 20,000 | 0.313 | 0.051 | 6.13× | 0.273 | 0.274 | 10/10 |
| Small commits | 20,000 | 0.205 | 0.034 | 6.01× | 0.061 | 0.059 | 10/10 |
| Indexed update commit | 20,000 | 0.147 | 0.060 | 2.45× | 0.172 | 0.167 | 10/10 |
| Range delete commit | 20,000 | 0.186 | 0.044 | 4.25× | 0.110 | 0.107 | 10/10 |
| Update and delete rollback | 20,000 | 0.253 | 0.037 | 6.92× | 0.058 | 0.057 | 10/10 |
| Key hits and misses | 100,000 | 0.503 | 0.303 | 1.66× | 0.409 | 0.375 | 10/10 |
| Secondary index | 100,000 | 12.109 | 2.271 | 5.33× | 5.543 | 5.064 | 10/10 |
| Primary key ranges | 100,000 | 0.345 | 0.153 | 2.25× | 0.272 | 0.253 | 10/10 |
| Aggregate | 100,000 | 47.180 | 4.272 | 11.04× | 23.643 | 23.364 | 10/10 |
| Numeric filter | 100,000 | 51.244 | 5.703 | 8.99× | 25.245 | 24.564 | 10/10 |
| Text filter | 100,000 | 100.095 | 11.024 | 9.08× | 37.790 | 37.028 | 10/10 |
| Group by | 100,000 | 50.138 | 10.605 | 4.73× | 102.652 | 95.607 | 10/10 |
| Inner join | 100,000 | 0.402 | 0.153 | 2.62× | 0.338 | 0.299 | 10/10 |
| Sort with limit | 100,000 | 13.087 | 2.858 | 4.58× | 17.013 | 16.212 | 10/10 |
| Top 3 per team | 100,000 | 119.915 | 3.149 | 38.08× | 43.998 | 41.990 | 10/10 |
| Filtered aggregate | 100,000 | 12.840 | 3.574 | 3.59× | 28.148 | 26.337 | 10/10 |
| Date bucketing | 100,000 | 19.831 | 1.932 | 10.27× | 16.448 | 16.091 | 10/10 |
| JSON extraction | 100,000 | 35.915 | 2.395 | 15.00× | 21.162 | 20.392 | 10/10 |
| Bulk append | 100,000 | 1.782 | 0.346 | 5.15× | 0.743 | 0.626 | 10/10 |
| Small commits | 100,000 | 0.904 | 0.044 | 20.43× | 0.086 | 0.060 | 10/10 |
| Indexed update commit | 100,000 | 1.060 | 0.094 | 11.23× | 0.277 | 0.217 | 10/10 |
| Range delete commit | 100,000 | 1.378 | 0.121 | 11.43× | 0.211 | 0.151 | 10/10 |
| Update and delete rollback | 100,000 | 2.261 | 0.048 | 47.48× | 0.100 | 0.070 | 10/10 |
