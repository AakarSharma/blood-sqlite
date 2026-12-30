# Blood performance across revisions

Earlier build `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current build `d6acbda205e1489e8417c089d5a8c1301fb5a38f`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 65 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 1.955 | 2.080 | 0.94× | 2.113 | 2.222 | 10/10 |
| Memory bulk insert | 1,000 | 2.666 | 2.257 | 1.18× | 2.720 | 2.806 | 10/10 |
| File bulk create | 1,000 | 10.730 | 10.607 | 1.01× | 3.164 | 3.406 | 0/10 |
| File bulk append | 1,000 | 9.695 | 10.536 | 0.92× | 2.911 | 3.343 | 0/10 |
| File small commits | 1,000 | 34.690 | 34.063 | 1.02× | 4.165 | 4.312 | 0/10 |
| File indexed update commit | 1,000 | 10.047 | 10.205 | 0.98× | 2.818 | 3.287 | 0/10 |
| File range delete commit | 1,000 | 9.728 | 10.115 | 0.96× | 2.734 | 2.852 | 0/10 |
| File update and delete rollback | 1,000 | 2.320 | 2.949 | 0.79× | 2.580 | 3.005 | 7/10 |
| File key hits and misses | 1,000 | 2.653 | 3.010 | 0.88× | 4.068 | 4.840 | 10/10 |
| File secondary index | 1,000 | 2.249 | 2.546 | 0.88× | 2.577 | 2.928 | 9/10 |
| File primary key ranges | 1,000 | 2.447 | 2.714 | 0.90× | 2.806 | 3.149 | 9/10 |
| File aggregate | 1,000 | 2.547 | 3.134 | 0.81× | 2.564 | 3.468 | 6/10 |
| File numeric filter | 1,000 | 2.713 | 2.546 | 1.07× | 2.935 | 2.872 | 10/10 |
| File text filter | 1,000 | 3.469 | 2.524 | 1.37× | 3.277 | 3.037 | 10/10 |
| File group by | 1,000 | 2.989 | 2.522 | 1.19× | 3.427 | 3.241 | 10/10 |
| File inner join | 1,000 | 3.102 | 2.604 | 1.19× | 3.603 | 3.350 | 10/10 |
| File sort with limit | 1,000 | 2.624 | 2.904 | 0.90× | 2.786 | 3.599 | 10/10 |
| File top 3 per team | 1,000 | 2.705 | 2.995 | 0.90× | 2.764 | 3.716 | 10/10 |
| File filtered aggregate | 1,000 | 2.413 | 2.610 | 0.92× | 2.614 | 2.921 | 8/10 |
| File date bucketing | 1,000 | 2.496 | 2.459 | 1.01× | 2.496 | 2.746 | 8/10 |
| File json extraction | 1,000 | 3.440 | 2.749 | 1.25× | 3.190 | 3.000 | 8/10 |
| File reopen and key hit | 1,000 | 2.166 | 2.393 | 0.91× | 2.324 | 2.572 | 6/10 |
| Memory bulk insert | 5,000 | 5.383 | 3.948 | 1.36× | 4.593 | 4.958 | 10/10 |
| File bulk create | 5,000 | 13.348 | 11.510 | 1.16× | 4.959 | 5.694 | 0/10 |
| File bulk append | 5,000 | 10.805 | 11.006 | 0.98× | 3.112 | 3.521 | 0/10 |
| File small commits | 5,000 | 33.420 | 33.381 | 1.00× | 3.944 | 4.422 | 0/10 |
| File indexed update commit | 5,000 | 10.925 | 10.743 | 1.02× | 2.947 | 3.411 | 0/10 |
| File range delete commit | 5,000 | 11.301 | 10.825 | 1.04× | 2.803 | 3.162 | 0/10 |
| File update and delete rollback | 5,000 | 2.892 | 2.654 | 1.09× | 2.690 | 2.880 | 9/10 |
| File key hits and misses | 5,000 | 2.685 | 4.363 | 0.62× | 4.120 | 5.810 | 10/10 |
| File secondary index | 5,000 | 2.632 | 3.817 | 0.69× | 2.903 | 4.310 | 6/10 |
| File primary key ranges | 5,000 | 2.543 | 3.883 | 0.65× | 2.863 | 4.185 | 6/10 |
| File aggregate | 5,000 | 4.306 | 3.477 | 1.24× | 3.501 | 5.012 | 10/10 |
| File numeric filter | 5,000 | 4.948 | 3.252 | 1.52× | 3.619 | 4.205 | 10/10 |
| File text filter | 5,000 | 6.434 | 2.988 | 2.15× | 4.233 | 4.865 | 10/10 |
| File group by | 5,000 | 4.388 | 3.051 | 1.44× | 5.231 | 5.920 | 10/10 |
| File inner join | 5,000 | 2.607 | 2.888 | 0.90× | 2.972 | 3.249 | 10/10 |
| File sort with limit | 5,000 | 3.461 | 2.926 | 1.18× | 3.441 | 4.045 | 10/10 |
| File top 3 per team | 5,000 | 4.910 | 3.037 | 1.62× | 4.038 | 4.280 | 10/10 |
| File filtered aggregate | 5,000 | 3.326 | 2.818 | 1.18× | 3.262 | 3.533 | 10/10 |
| File date bucketing | 5,000 | 3.633 | 2.789 | 1.30× | 3.022 | 3.899 | 10/10 |
| File json extraction | 5,000 | 4.433 | 3.528 | 1.26× | 3.333 | 3.764 | 8/10 |
| File reopen and key hit | 5,000 | 2.138 | 2.307 | 0.93× | 2.308 | 2.527 | 9/10 |
| Memory bulk insert | 20,000 | 16.307 | 8.690 | 1.88× | 11.877 | 13.049 | 10/10 |
| File bulk create | 20,000 | 24.870 | 18.438 | 1.35× | 12.410 | 13.664 | 0/10 |
| File bulk append | 20,000 | 14.948 | 12.055 | 1.24× | 3.887 | 4.521 | 0/10 |
| File small commits | 20,000 | 41.055 | 34.129 | 1.20× | 4.716 | 4.833 | 0/10 |
| File indexed update commit | 20,000 | 14.828 | 12.621 | 1.17× | 3.924 | 4.920 | 0/10 |
| File range delete commit | 20,000 | 16.096 | 12.304 | 1.31× | 4.402 | 4.131 | 0/10 |
| File update and delete rollback | 20,000 | 6.470 | 3.758 | 1.72× | 4.275 | 3.951 | 5/10 |
| File key hits and misses | 20,000 | 3.739 | 2.938 | 1.27× | 5.222 | 4.418 | 10/10 |
| File secondary index | 20,000 | 5.562 | 4.067 | 1.37× | 5.349 | 4.674 | 10/10 |
| File primary key ranges | 20,000 | 3.510 | 2.816 | 1.25× | 3.738 | 3.136 | 10/10 |
| File aggregate | 20,000 | 13.003 | 3.230 | 4.03× | 8.528 | 7.440 | 10/10 |
| File numeric filter | 20,000 | 15.938 | 3.985 | 4.00× | 8.944 | 7.736 | 10/10 |
| File text filter | 20,000 | 20.974 | 4.474 | 4.69× | 10.680 | 10.030 | 10/10 |
| File group by | 20,000 | 11.834 | 3.841 | 3.08× | 16.906 | 16.521 | 10/10 |
| File inner join | 20,000 | 2.956 | 2.617 | 1.13× | 3.295 | 3.209 | 10/10 |
| File sort with limit | 20,000 | 7.601 | 3.437 | 2.21× | 6.519 | 6.244 | 10/10 |
| File top 3 per team | 20,000 | 14.796 | 3.460 | 4.28× | 9.631 | 10.343 | 10/10 |
| File filtered aggregate | 20,000 | 7.059 | 3.340 | 2.11× | 6.420 | 6.664 | 10/10 |
| File date bucketing | 20,000 | 8.646 | 3.405 | 2.54× | 5.284 | 5.436 | 10/10 |
| File json extraction | 20,000 | 11.960 | 4.061 | 2.95× | 6.606 | 7.119 | 10/10 |
| File reopen and key hit | 20,000 | 2.320 | 2.366 | 0.98× | 2.459 | 2.598 | 9/10 |
| Memory bulk insert | 100,000 | 79.838 | 34.322 | 2.33× | 55.874 | 59.930 | 10/10 |
| File bulk create | 100,000 | 91.734 | 45.378 | 2.02× | 57.335 | 58.672 | 10/10 |
| File bulk append | 100,000 | 36.901 | 17.398 | 2.12× | 6.711 | 7.136 | 0/10 |
| File small commits | 100,000 | 77.062 | 46.372 | 1.66× | 4.727 | 5.082 | 0/10 |
| File indexed update commit | 100,000 | 36.618 | 16.690 | 2.19× | 4.955 | 4.972 | 0/10 |
| File range delete commit | 100,000 | 38.196 | 16.927 | 2.26× | 5.107 | 4.844 | 0/10 |
| File update and delete rollback | 100,000 | 24.055 | 7.308 | 3.29× | 3.946 | 4.185 | 0/10 |
| File key hits and misses | 100,000 | 3.621 | 3.189 | 1.14× | 5.158 | 4.742 | 10/10 |
| File secondary index | 100,000 | 13.526 | 9.061 | 1.49× | 17.245 | 17.007 | 10/10 |
| File primary key ranges | 100,000 | 3.779 | 3.222 | 1.17× | 3.752 | 3.604 | 9/10 |
| File aggregate | 100,000 | 64.261 | 6.868 | 9.36× | 29.034 | 28.644 | 10/10 |
| File numeric filter | 100,000 | 69.079 | 11.209 | 6.16× | 31.143 | 32.461 | 10/10 |
| File text filter | 100,000 | 111.016 | 13.617 | 8.15× | 42.714 | 43.977 | 10/10 |
| File group by | 100,000 | 58.593 | 10.306 | 5.69× | 101.068 | 101.296 | 10/10 |
| File inner join | 100,000 | 3.456 | 3.422 | 1.01× | 3.399 | 4.041 | 10/10 |
| File sort with limit | 100,000 | 31.715 | 8.920 | 3.56× | 21.488 | 22.686 | 10/10 |
| File top 3 per team | 100,000 | 107.410 | 8.096 | 13.27× | 46.097 | 46.560 | 10/10 |
| File filtered aggregate | 100,000 | 36.392 | 8.308 | 4.38× | 31.377 | 31.249 | 10/10 |
| File date bucketing | 100,000 | 42.974 | 7.954 | 5.40× | 21.154 | 21.010 | 10/10 |
| File json extraction | 100,000 | 58.738 | 9.826 | 5.98× | 23.883 | 24.348 | 10/10 |
| File reopen and key hit | 100,000 | 3.140 | 2.565 | 1.22× | 3.035 | 2.931 | 10/10 |

## In-memory SQL time

Blood's median fell in 72 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.319 | 0.287 | 1.11× | 0.325 | 0.326 | 10/10 |
| Secondary index | 1,000 | 0.063 | 0.054 | 1.16× | 0.079 | 0.082 | 10/10 |
| Primary key ranges | 1,000 | 0.218 | 0.115 | 1.89× | 0.218 | 0.217 | 10/10 |
| Aggregate | 1,000 | 0.303 | 0.039 | 7.70× | 0.227 | 0.230 | 10/10 |
| Numeric filter | 1,000 | 0.451 | 0.060 | 7.54× | 0.247 | 0.248 | 10/10 |
| Text filter | 1,000 | 0.733 | 0.086 | 8.51× | 0.367 | 0.373 | 10/10 |
| Group by | 1,000 | 0.362 | 0.115 | 3.14× | 0.582 | 0.584 | 10/10 |
| Inner join | 1,000 | 0.315 | 0.137 | 2.30× | 0.281 | 0.281 | 10/10 |
| Sort with limit | 1,000 | 0.284 | 0.091 | 3.12× | 0.337 | 0.332 | 10/10 |
| Top 3 per team | 1,000 | 0.375 | 0.071 | 5.28× | 0.339 | 0.390 | 10/10 |
| Filtered aggregate | 1,000 | 0.122 | 0.053 | 2.32× | 0.174 | 0.194 | 10/10 |
| Date bucketing | 1,000 | 0.180 | 0.027 | 6.54× | 0.128 | 0.130 | 10/10 |
| JSON extraction | 1,000 | 0.330 | 0.035 | 9.44× | 0.200 | 0.206 | 10/10 |
| Bulk append | 1,000 | 0.139 | 0.055 | 2.52× | 0.140 | 0.141 | 10/10 |
| Small commits | 1,000 | 0.030 | 0.030 | 1.02× | 0.036 | 0.037 | 9/10 |
| Indexed update commit | 1,000 | 0.040 | 0.035 | 1.14× | 0.072 | 0.071 | 10/10 |
| Range delete commit | 1,000 | 0.028 | 0.026 | 1.06× | 0.041 | 0.043 | 10/10 |
| Update and delete rollback | 1,000 | 0.043 | 0.030 | 1.42× | 0.041 | 0.042 | 10/10 |
| Key hits and misses | 5,000 | 0.339 | 0.288 | 1.18× | 0.347 | 0.355 | 10/10 |
| Secondary index | 5,000 | 0.183 | 0.093 | 1.97× | 0.264 | 0.277 | 10/10 |
| Primary key ranges | 5,000 | 0.238 | 0.122 | 1.94× | 0.226 | 0.233 | 10/10 |
| Aggregate | 5,000 | 1.638 | 0.099 | 16.48× | 1.230 | 1.169 | 10/10 |
| Numeric filter | 5,000 | 2.259 | 0.183 | 12.36× | 1.220 | 1.238 | 10/10 |
| Text filter | 5,000 | 3.968 | 0.303 | 13.09× | 1.867 | 1.853 | 10/10 |
| Group by | 5,000 | 1.723 | 0.311 | 5.53× | 2.958 | 3.010 | 10/10 |
| Inner join | 5,000 | 0.331 | 0.136 | 2.44× | 0.297 | 0.296 | 10/10 |
| Sort with limit | 5,000 | 0.734 | 0.186 | 3.95× | 1.044 | 1.101 | 10/10 |
| Top 3 per team | 5,000 | 2.121 | 0.123 | 17.31× | 1.696 | 1.709 | 10/10 |
| Filtered aggregate | 5,000 | 0.543 | 0.104 | 5.21× | 0.859 | 0.873 | 10/10 |
| Date bucketing | 5,000 | 0.908 | 0.068 | 13.37× | 0.616 | 0.617 | 10/10 |
| JSON extraction | 5,000 | 1.793 | 0.109 | 16.47× | 1.029 | 1.014 | 10/10 |
| Bulk append | 5,000 | 0.196 | 0.049 | 3.97× | 0.199 | 0.183 | 10/10 |
| Small commits | 5,000 | 0.078 | 0.032 | 2.43× | 0.055 | 0.048 | 10/10 |
| Indexed update commit | 5,000 | 0.097 | 0.055 | 1.77× | 0.159 | 0.145 | 10/10 |
| Range delete commit | 5,000 | 0.074 | 0.040 | 1.88× | 0.087 | 0.083 | 10/10 |
| Update and delete rollback | 5,000 | 0.096 | 0.038 | 2.52× | 0.055 | 0.052 | 10/10 |
| Key hits and misses | 20,000 | 0.440 | 0.313 | 1.40× | 0.366 | 0.366 | 9/10 |
| Secondary index | 20,000 | 0.747 | 0.256 | 2.92× | 1.042 | 1.046 | 10/10 |
| Primary key ranges | 20,000 | 0.246 | 0.117 | 2.11× | 0.247 | 0.247 | 10/10 |
| Aggregate | 20,000 | 6.396 | 0.339 | 18.87× | 4.625 | 4.761 | 10/10 |
| Numeric filter | 20,000 | 9.140 | 0.664 | 13.76× | 4.894 | 4.922 | 10/10 |
| Text filter | 20,000 | 15.806 | 1.203 | 13.14× | 7.394 | 7.375 | 10/10 |
| Group by | 20,000 | 6.722 | 1.220 | 5.51× | 13.938 | 14.280 | 10/10 |
| Inner join | 20,000 | 0.345 | 0.137 | 2.52× | 0.306 | 0.312 | 10/10 |
| Sort with limit | 20,000 | 2.308 | 0.392 | 5.88× | 3.485 | 3.451 | 10/10 |
| Top 3 per team | 20,000 | 9.272 | 0.414 | 22.41× | 6.944 | 7.077 | 10/10 |
| Filtered aggregate | 20,000 | 2.185 | 0.348 | 6.28× | 4.069 | 3.857 | 10/10 |
| Date bucketing | 20,000 | 3.660 | 0.225 | 16.28× | 2.525 | 2.490 | 10/10 |
| JSON extraction | 20,000 | 6.905 | 0.400 | 17.26× | 4.037 | 4.034 | 10/10 |
| Bulk append | 20,000 | 0.313 | 0.057 | 5.48× | 0.273 | 0.296 | 10/10 |
| Small commits | 20,000 | 0.205 | 0.033 | 6.12× | 0.061 | 0.062 | 10/10 |
| Indexed update commit | 20,000 | 0.147 | 0.067 | 2.21× | 0.172 | 0.173 | 10/10 |
| Range delete commit | 20,000 | 0.186 | 0.049 | 3.81× | 0.110 | 0.113 | 10/10 |
| Update and delete rollback | 20,000 | 0.253 | 0.039 | 6.52× | 0.058 | 0.059 | 10/10 |
| Key hits and misses | 100,000 | 0.503 | 0.360 | 1.40× | 0.409 | 0.375 | 9/10 |
| Secondary index | 100,000 | 12.109 | 2.685 | 4.51× | 5.543 | 5.362 | 10/10 |
| Primary key ranges | 100,000 | 0.345 | 0.146 | 2.37× | 0.272 | 0.235 | 10/10 |
| Aggregate | 100,000 | 47.180 | 4.574 | 10.31× | 23.643 | 23.577 | 10/10 |
| Numeric filter | 100,000 | 51.244 | 6.312 | 8.12× | 25.245 | 24.927 | 10/10 |
| Text filter | 100,000 | 100.095 | 11.459 | 8.73× | 37.790 | 37.027 | 10/10 |
| Group by | 100,000 | 50.138 | 11.936 | 4.20× | 102.652 | 96.184 | 10/10 |
| Inner join | 100,000 | 0.402 | 0.154 | 2.61× | 0.338 | 0.301 | 10/10 |
| Sort with limit | 100,000 | 13.087 | 3.074 | 4.26× | 17.013 | 16.254 | 10/10 |
| Top 3 per team | 100,000 | 119.915 | 3.391 | 35.36× | 43.998 | 41.966 | 10/10 |
| Filtered aggregate | 100,000 | 12.840 | 3.985 | 3.22× | 28.148 | 26.461 | 10/10 |
| Date bucketing | 100,000 | 19.831 | 2.322 | 8.54× | 16.448 | 16.674 | 10/10 |
| JSON extraction | 100,000 | 35.915 | 2.702 | 13.29× | 21.162 | 20.748 | 10/10 |
| Bulk append | 100,000 | 1.782 | 0.400 | 4.46× | 0.743 | 0.658 | 10/10 |
| Small commits | 100,000 | 0.904 | 0.045 | 19.97× | 0.086 | 0.063 | 10/10 |
| Indexed update commit | 100,000 | 1.060 | 0.104 | 10.15× | 0.277 | 0.212 | 10/10 |
| Range delete commit | 100,000 | 1.378 | 0.133 | 10.39× | 0.211 | 0.146 | 10/10 |
| Update and delete rollback | 100,000 | 2.261 | 0.054 | 41.80× | 0.100 | 0.069 | 10/10 |
