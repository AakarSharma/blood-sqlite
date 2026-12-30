# Blood performance across revisions

Earlier build `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current build `fe9dd531e307a5f5037c07a9616a318600ce4358`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 73 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 1.955 | 2.047 | 0.96× | 2.113 | 2.140 | 10/10 |
| Memory bulk insert | 1,000 | 2.666 | 2.610 | 1.02× | 2.720 | 3.189 | 9/10 |
| File bulk create | 1,000 | 10.730 | 10.585 | 1.01× | 3.164 | 3.381 | 0/10 |
| File bulk append | 1,000 | 9.695 | 10.604 | 0.91× | 2.911 | 3.145 | 0/10 |
| File small commits | 1,000 | 34.690 | 33.982 | 1.02× | 4.165 | 4.210 | 0/10 |
| File indexed update commit | 1,000 | 10.047 | 10.389 | 0.97× | 2.818 | 3.039 | 0/10 |
| File range delete commit | 1,000 | 9.728 | 9.734 | 1.00× | 2.734 | 2.831 | 0/10 |
| File update and delete rollback | 1,000 | 2.320 | 2.327 | 1.00× | 2.580 | 2.713 | 10/10 |
| File key hits and misses | 1,000 | 2.653 | 2.909 | 0.91× | 4.068 | 4.663 | 10/10 |
| File secondary index | 1,000 | 2.249 | 2.715 | 0.83× | 2.577 | 3.253 | 10/10 |
| File primary key ranges | 1,000 | 2.447 | 2.720 | 0.90× | 2.806 | 3.371 | 10/10 |
| File aggregate | 1,000 | 2.547 | 2.460 | 1.04× | 2.564 | 2.904 | 10/10 |
| File numeric filter | 1,000 | 2.713 | 2.520 | 1.08× | 2.935 | 2.994 | 10/10 |
| File text filter | 1,000 | 3.469 | 2.491 | 1.39× | 3.277 | 3.086 | 10/10 |
| File group by | 1,000 | 2.989 | 2.489 | 1.20× | 3.427 | 3.147 | 10/10 |
| File inner join | 1,000 | 3.102 | 2.337 | 1.33× | 3.603 | 3.154 | 10/10 |
| File sort with limit | 1,000 | 2.624 | 2.456 | 1.07× | 2.786 | 2.952 | 9/10 |
| File top 3 per team | 1,000 | 2.705 | 2.366 | 1.14× | 2.764 | 2.912 | 10/10 |
| File filtered aggregate | 1,000 | 2.413 | 2.455 | 0.98× | 2.614 | 2.713 | 10/10 |
| File date bucketing | 1,000 | 2.496 | 2.284 | 1.09× | 2.496 | 2.539 | 10/10 |
| File json extraction | 1,000 | 3.440 | 2.273 | 1.51× | 3.190 | 2.621 | 9/10 |
| File reopen and key hit | 1,000 | 2.166 | 2.211 | 0.98× | 2.324 | 2.412 | 10/10 |
| Memory bulk insert | 5,000 | 5.383 | 3.441 | 1.56× | 4.593 | 4.657 | 10/10 |
| File bulk create | 5,000 | 13.348 | 11.768 | 1.13× | 4.959 | 5.124 | 0/10 |
| File bulk append | 5,000 | 10.805 | 10.476 | 1.03× | 3.112 | 3.233 | 0/10 |
| File small commits | 5,000 | 33.420 | 32.945 | 1.01× | 3.944 | 4.304 | 0/10 |
| File indexed update commit | 5,000 | 10.925 | 10.188 | 1.07× | 2.947 | 3.329 | 0/10 |
| File range delete commit | 5,000 | 11.301 | 10.923 | 1.03× | 2.803 | 3.383 | 0/10 |
| File update and delete rollback | 5,000 | 2.892 | 2.473 | 1.17× | 2.690 | 2.797 | 10/10 |
| File key hits and misses | 5,000 | 2.685 | 2.741 | 0.98× | 4.120 | 4.470 | 10/10 |
| File secondary index | 5,000 | 2.632 | 2.451 | 1.07× | 2.903 | 2.989 | 10/10 |
| File primary key ranges | 5,000 | 2.543 | 2.356 | 1.08× | 2.863 | 2.938 | 10/10 |
| File aggregate | 5,000 | 4.306 | 2.360 | 1.82× | 3.501 | 3.587 | 10/10 |
| File numeric filter | 5,000 | 4.948 | 2.619 | 1.89× | 3.619 | 3.710 | 10/10 |
| File text filter | 5,000 | 6.434 | 2.734 | 2.35× | 4.233 | 4.261 | 10/10 |
| File group by | 5,000 | 4.388 | 2.594 | 1.69× | 5.231 | 5.451 | 10/10 |
| File inner join | 5,000 | 2.607 | 2.343 | 1.11× | 2.972 | 2.969 | 10/10 |
| File sort with limit | 5,000 | 3.461 | 2.534 | 1.37× | 3.441 | 3.572 | 10/10 |
| File top 3 per team | 5,000 | 4.910 | 2.439 | 2.01× | 4.038 | 4.102 | 10/10 |
| File filtered aggregate | 5,000 | 3.326 | 2.406 | 1.38× | 3.262 | 3.265 | 10/10 |
| File date bucketing | 5,000 | 3.633 | 2.425 | 1.50× | 3.022 | 3.127 | 10/10 |
| File json extraction | 5,000 | 4.433 | 2.489 | 1.78× | 3.333 | 3.435 | 10/10 |
| File reopen and key hit | 5,000 | 2.138 | 2.152 | 0.99× | 2.308 | 2.365 | 10/10 |
| Memory bulk insert | 20,000 | 16.307 | 7.814 | 2.09× | 11.877 | 12.173 | 10/10 |
| File bulk create | 20,000 | 24.870 | 15.808 | 1.57× | 12.410 | 12.706 | 0/10 |
| File bulk append | 20,000 | 14.948 | 10.954 | 1.36× | 3.887 | 3.849 | 0/10 |
| File small commits | 20,000 | 41.055 | 33.791 | 1.21× | 4.716 | 4.179 | 0/10 |
| File indexed update commit | 20,000 | 14.828 | 10.672 | 1.39× | 3.924 | 3.411 | 0/10 |
| File range delete commit | 20,000 | 16.096 | 11.148 | 1.44× | 4.402 | 3.236 | 0/10 |
| File update and delete rollback | 20,000 | 6.470 | 2.882 | 2.25× | 4.275 | 2.888 | 7/10 |
| File key hits and misses | 20,000 | 3.739 | 2.711 | 1.38× | 5.222 | 4.315 | 10/10 |
| File secondary index | 20,000 | 5.562 | 2.858 | 1.95× | 5.349 | 4.057 | 10/10 |
| File primary key ranges | 20,000 | 3.510 | 2.430 | 1.44× | 3.738 | 2.991 | 10/10 |
| File aggregate | 20,000 | 13.003 | 2.947 | 4.41× | 8.528 | 7.174 | 10/10 |
| File numeric filter | 20,000 | 15.938 | 3.630 | 4.39× | 8.944 | 7.551 | 10/10 |
| File text filter | 20,000 | 20.974 | 4.081 | 5.14× | 10.680 | 9.914 | 10/10 |
| File group by | 20,000 | 11.834 | 3.587 | 3.30× | 16.906 | 16.441 | 10/10 |
| File inner join | 20,000 | 2.956 | 2.421 | 1.22× | 3.295 | 3.049 | 10/10 |
| File sort with limit | 20,000 | 7.601 | 3.367 | 2.26× | 6.519 | 6.134 | 10/10 |
| File top 3 per team | 20,000 | 14.796 | 3.071 | 4.82× | 9.631 | 9.507 | 10/10 |
| File filtered aggregate | 20,000 | 7.059 | 3.072 | 2.30× | 6.420 | 6.488 | 10/10 |
| File date bucketing | 20,000 | 8.646 | 2.892 | 2.99× | 5.284 | 5.057 | 10/10 |
| File json extraction | 20,000 | 11.960 | 3.418 | 3.50× | 6.606 | 6.577 | 10/10 |
| File reopen and key hit | 20,000 | 2.320 | 2.274 | 1.02× | 2.459 | 2.441 | 10/10 |
| Memory bulk insert | 100,000 | 79.838 | 31.835 | 2.51× | 55.874 | 57.061 | 10/10 |
| File bulk create | 100,000 | 91.734 | 43.613 | 2.10× | 57.335 | 58.115 | 10/10 |
| File bulk append | 100,000 | 36.901 | 15.925 | 2.32× | 6.711 | 6.898 | 0/10 |
| File small commits | 100,000 | 77.062 | 40.425 | 1.91× | 4.727 | 4.551 | 0/10 |
| File indexed update commit | 100,000 | 36.618 | 15.799 | 2.32× | 4.955 | 4.667 | 0/10 |
| File range delete commit | 100,000 | 38.196 | 15.136 | 2.52× | 5.107 | 4.692 | 0/10 |
| File update and delete rollback | 100,000 | 24.055 | 5.400 | 4.45× | 3.946 | 3.623 | 0/10 |
| File key hits and misses | 100,000 | 3.621 | 3.021 | 1.20× | 5.158 | 4.688 | 10/10 |
| File secondary index | 100,000 | 13.526 | 5.208 | 2.60× | 17.245 | 16.797 | 10/10 |
| File primary key ranges | 100,000 | 3.779 | 2.675 | 1.41× | 3.752 | 3.278 | 10/10 |
| File aggregate | 100,000 | 64.261 | 5.930 | 10.84× | 29.034 | 28.384 | 10/10 |
| File numeric filter | 100,000 | 69.079 | 9.160 | 7.54× | 31.143 | 31.097 | 10/10 |
| File text filter | 100,000 | 111.016 | 11.941 | 9.30× | 42.714 | 42.903 | 10/10 |
| File group by | 100,000 | 58.593 | 9.139 | 6.41× | 101.068 | 100.614 | 10/10 |
| File inner join | 100,000 | 3.456 | 2.576 | 1.34× | 3.399 | 3.336 | 10/10 |
| File sort with limit | 100,000 | 31.715 | 7.494 | 4.23× | 21.488 | 21.079 | 10/10 |
| File top 3 per team | 100,000 | 107.410 | 6.549 | 16.40× | 46.097 | 45.987 | 10/10 |
| File filtered aggregate | 100,000 | 36.392 | 7.158 | 5.08× | 31.377 | 32.053 | 10/10 |
| File date bucketing | 100,000 | 42.974 | 5.737 | 7.49× | 21.154 | 19.647 | 10/10 |
| File json extraction | 100,000 | 58.738 | 8.274 | 7.10× | 23.883 | 23.466 | 10/10 |
| File reopen and key hit | 100,000 | 3.140 | 2.491 | 1.26× | 3.035 | 2.725 | 10/10 |

## In-memory SQL time

Blood's median fell in 72 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.319 | 0.267 | 1.20× | 0.325 | 0.324 | 10/10 |
| Secondary index | 1,000 | 0.063 | 0.049 | 1.28× | 0.079 | 0.081 | 10/10 |
| Primary key ranges | 1,000 | 0.218 | 0.115 | 1.89× | 0.218 | 0.220 | 10/10 |
| Aggregate | 1,000 | 0.303 | 0.038 | 8.04× | 0.227 | 0.233 | 10/10 |
| Numeric filter | 1,000 | 0.451 | 0.060 | 7.48× | 0.247 | 0.254 | 10/10 |
| Text filter | 1,000 | 0.733 | 0.085 | 8.60× | 0.367 | 0.378 | 10/10 |
| Group by | 1,000 | 0.362 | 0.115 | 3.16× | 0.582 | 0.605 | 10/10 |
| Inner join | 1,000 | 0.315 | 0.135 | 2.33× | 0.281 | 0.280 | 10/10 |
| Sort with limit | 1,000 | 0.284 | 0.090 | 3.14× | 0.337 | 0.339 | 10/10 |
| Top 3 per team | 1,000 | 0.375 | 0.060 | 6.28× | 0.339 | 0.344 | 10/10 |
| Filtered aggregate | 1,000 | 0.122 | 0.046 | 2.68× | 0.174 | 0.175 | 10/10 |
| Date bucketing | 1,000 | 0.180 | 0.027 | 6.58× | 0.128 | 0.128 | 10/10 |
| JSON extraction | 1,000 | 0.330 | 0.033 | 9.97× | 0.200 | 0.202 | 10/10 |
| Bulk append | 1,000 | 0.139 | 0.052 | 2.66× | 0.140 | 0.140 | 10/10 |
| Small commits | 1,000 | 0.030 | 0.029 | 1.06× | 0.036 | 0.036 | 10/10 |
| Indexed update commit | 1,000 | 0.040 | 0.033 | 1.21× | 0.072 | 0.070 | 10/10 |
| Range delete commit | 1,000 | 0.028 | 0.021 | 1.29× | 0.041 | 0.041 | 10/10 |
| Update and delete rollback | 1,000 | 0.043 | 0.028 | 1.54× | 0.041 | 0.041 | 10/10 |
| Key hits and misses | 5,000 | 0.339 | 0.259 | 1.31× | 0.347 | 0.353 | 10/10 |
| Secondary index | 5,000 | 0.183 | 0.082 | 2.22× | 0.264 | 0.271 | 10/10 |
| Primary key ranges | 5,000 | 0.238 | 0.111 | 2.14× | 0.226 | 0.236 | 10/10 |
| Aggregate | 5,000 | 1.638 | 0.092 | 17.76× | 1.230 | 1.167 | 10/10 |
| Numeric filter | 5,000 | 2.259 | 0.173 | 13.08× | 1.220 | 1.228 | 10/10 |
| Text filter | 5,000 | 3.968 | 0.306 | 12.99× | 1.867 | 1.836 | 10/10 |
| Group by | 5,000 | 1.723 | 0.318 | 5.41× | 2.958 | 2.953 | 10/10 |
| Inner join | 5,000 | 0.331 | 0.133 | 2.48× | 0.297 | 0.300 | 10/10 |
| Sort with limit | 5,000 | 0.734 | 0.161 | 4.55× | 1.044 | 1.030 | 10/10 |
| Top 3 per team | 5,000 | 2.121 | 0.118 | 18.00× | 1.696 | 1.693 | 10/10 |
| Filtered aggregate | 5,000 | 0.543 | 0.096 | 5.65× | 0.859 | 0.855 | 10/10 |
| Date bucketing | 5,000 | 0.908 | 0.064 | 14.17× | 0.616 | 0.625 | 10/10 |
| JSON extraction | 5,000 | 1.793 | 0.103 | 17.35× | 1.029 | 1.014 | 10/10 |
| Bulk append | 5,000 | 0.196 | 0.044 | 4.44× | 0.199 | 0.178 | 10/10 |
| Small commits | 5,000 | 0.078 | 0.030 | 2.64× | 0.055 | 0.050 | 10/10 |
| Indexed update commit | 5,000 | 0.097 | 0.048 | 2.01× | 0.159 | 0.150 | 10/10 |
| Range delete commit | 5,000 | 0.074 | 0.026 | 2.91× | 0.087 | 0.081 | 10/10 |
| Update and delete rollback | 5,000 | 0.096 | 0.031 | 3.11× | 0.055 | 0.048 | 10/10 |
| Key hits and misses | 20,000 | 0.440 | 0.274 | 1.61× | 0.366 | 0.367 | 10/10 |
| Secondary index | 20,000 | 0.747 | 0.244 | 3.06× | 1.042 | 1.044 | 10/10 |
| Primary key ranges | 20,000 | 0.246 | 0.120 | 2.05× | 0.247 | 0.244 | 10/10 |
| Aggregate | 20,000 | 6.396 | 0.337 | 18.96× | 4.625 | 4.641 | 10/10 |
| Numeric filter | 20,000 | 9.140 | 0.660 | 13.85× | 4.894 | 4.932 | 10/10 |
| Text filter | 20,000 | 15.806 | 1.196 | 13.22× | 7.394 | 7.365 | 10/10 |
| Group by | 20,000 | 6.722 | 1.136 | 5.92× | 13.938 | 14.020 | 10/10 |
| Inner join | 20,000 | 0.345 | 0.144 | 2.40× | 0.306 | 0.310 | 10/10 |
| Sort with limit | 20,000 | 2.308 | 0.390 | 5.92× | 3.485 | 3.429 | 10/10 |
| Top 3 per team | 20,000 | 9.272 | 0.386 | 24.05× | 6.944 | 6.951 | 10/10 |
| Filtered aggregate | 20,000 | 2.185 | 0.340 | 6.43× | 4.069 | 3.920 | 10/10 |
| Date bucketing | 20,000 | 3.660 | 0.216 | 16.94× | 2.525 | 2.512 | 10/10 |
| JSON extraction | 20,000 | 6.905 | 0.403 | 17.15× | 4.037 | 4.059 | 10/10 |
| Bulk append | 20,000 | 0.313 | 0.049 | 6.43× | 0.273 | 0.282 | 10/10 |
| Small commits | 20,000 | 0.205 | 0.034 | 6.03× | 0.061 | 0.061 | 10/10 |
| Indexed update commit | 20,000 | 0.147 | 0.065 | 2.26× | 0.172 | 0.172 | 10/10 |
| Range delete commit | 20,000 | 0.186 | 0.046 | 4.02× | 0.110 | 0.112 | 10/10 |
| Update and delete rollback | 20,000 | 0.253 | 0.035 | 7.19× | 0.058 | 0.057 | 10/10 |
| Key hits and misses | 100,000 | 0.503 | 0.316 | 1.59× | 0.409 | 0.365 | 10/10 |
| Secondary index | 100,000 | 12.109 | 2.166 | 5.59× | 5.543 | 5.305 | 10/10 |
| Primary key ranges | 100,000 | 0.345 | 0.147 | 2.35× | 0.272 | 0.242 | 10/10 |
| Aggregate | 100,000 | 47.180 | 4.265 | 11.06× | 23.643 | 23.778 | 10/10 |
| Numeric filter | 100,000 | 51.244 | 5.765 | 8.89× | 25.245 | 24.968 | 10/10 |
| Text filter | 100,000 | 100.095 | 11.023 | 9.08× | 37.790 | 37.458 | 10/10 |
| Group by | 100,000 | 50.138 | 10.148 | 4.94× | 102.652 | 95.938 | 10/10 |
| Inner join | 100,000 | 0.402 | 0.159 | 2.53× | 0.338 | 0.303 | 10/10 |
| Sort with limit | 100,000 | 13.087 | 2.953 | 4.43× | 17.013 | 16.346 | 10/10 |
| Top 3 per team | 100,000 | 119.915 | 3.239 | 37.02× | 43.998 | 42.358 | 10/10 |
| Filtered aggregate | 100,000 | 12.840 | 3.287 | 3.91× | 28.148 | 26.192 | 10/10 |
| Date bucketing | 100,000 | 19.831 | 1.966 | 10.09× | 16.448 | 15.979 | 10/10 |
| JSON extraction | 100,000 | 35.915 | 2.411 | 14.90× | 21.162 | 20.528 | 10/10 |
| Bulk append | 100,000 | 1.782 | 0.371 | 4.81× | 0.743 | 0.642 | 10/10 |
| Small commits | 100,000 | 0.904 | 0.050 | 18.12× | 0.086 | 0.064 | 10/10 |
| Indexed update commit | 100,000 | 1.060 | 0.118 | 9.02× | 0.277 | 0.219 | 10/10 |
| Range delete commit | 100,000 | 1.378 | 0.136 | 10.14× | 0.211 | 0.146 | 10/10 |
| Update and delete rollback | 100,000 | 2.261 | 0.051 | 44.34× | 0.100 | 0.069 | 10/10 |
