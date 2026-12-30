# Blood performance across revisions

Earlier build `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current build `fe9dd531e307a5f5037c07a9616a318600ce4358`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 81 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.224 | 2.092 | 1.06× | 2.765 | 2.597 | 10/10 |
| Memory bulk insert | 1,000 | 2.814 | 2.443 | 1.15× | 3.418 | 3.447 | 10/10 |
| File bulk create | 1,000 | 10.651 | 10.925 | 0.97× | 3.659 | 3.964 | 0/10 |
| File bulk append | 1,000 | 10.488 | 11.116 | 0.94× | 3.418 | 3.600 | 0/10 |
| File small commits | 1,000 | 34.703 | 33.190 | 1.05× | 4.858 | 4.534 | 0/10 |
| File indexed update commit | 1,000 | 10.780 | 10.119 | 1.07× | 3.513 | 3.428 | 0/10 |
| File range delete commit | 1,000 | 10.335 | 10.057 | 1.03× | 3.165 | 3.138 | 0/10 |
| File update and delete rollback | 1,000 | 2.652 | 2.390 | 1.11× | 3.595 | 2.951 | 10/10 |
| File key hits and misses | 1,000 | 3.007 | 2.736 | 1.10× | 5.406 | 4.959 | 10/10 |
| File secondary index | 1,000 | 2.410 | 2.458 | 0.98× | 3.276 | 3.351 | 10/10 |
| File primary key ranges | 1,000 | 2.574 | 2.526 | 1.02× | 3.463 | 3.770 | 10/10 |
| File aggregate | 1,000 | 3.025 | 2.379 | 1.27× | 3.579 | 3.434 | 10/10 |
| File numeric filter | 1,000 | 2.910 | 2.460 | 1.18× | 3.477 | 3.366 | 10/10 |
| File text filter | 1,000 | 3.229 | 2.477 | 1.30× | 3.578 | 3.488 | 10/10 |
| File group by | 1,000 | 2.875 | 2.477 | 1.16× | 4.261 | 3.636 | 10/10 |
| File inner join | 1,000 | 2.807 | 2.396 | 1.17× | 4.164 | 3.648 | 10/10 |
| File sort with limit | 1,000 | 2.748 | 2.415 | 1.14× | 3.778 | 3.290 | 10/10 |
| File top 3 per team | 1,000 | 2.871 | 2.365 | 1.21× | 3.827 | 3.260 | 10/10 |
| File filtered aggregate | 1,000 | 2.643 | 2.373 | 1.11× | 3.551 | 3.087 | 10/10 |
| File date bucketing | 1,000 | 2.701 | 2.320 | 1.16× | 3.388 | 2.966 | 10/10 |
| File json extraction | 1,000 | 2.766 | 2.450 | 1.13× | 3.452 | 3.314 | 10/10 |
| File reopen and key hit | 1,000 | 2.232 | 2.335 | 0.96× | 2.873 | 3.183 | 10/10 |
| Memory bulk insert | 5,000 | 5.880 | 3.686 | 1.60× | 6.439 | 5.652 | 10/10 |
| File bulk create | 5,000 | 13.401 | 11.669 | 1.15× | 6.440 | 5.956 | 0/10 |
| File bulk append | 5,000 | 11.675 | 10.464 | 1.12× | 3.614 | 3.408 | 0/10 |
| File small commits | 5,000 | 34.224 | 33.509 | 1.02× | 4.726 | 4.818 | 0/10 |
| File indexed update commit | 5,000 | 11.056 | 9.858 | 1.12× | 3.553 | 3.583 | 0/10 |
| File range delete commit | 5,000 | 11.319 | 9.844 | 1.15× | 3.775 | 3.265 | 0/10 |
| File update and delete rollback | 5,000 | 3.203 | 2.618 | 1.22× | 3.671 | 3.138 | 10/10 |
| File key hits and misses | 5,000 | 2.953 | 2.733 | 1.08× | 5.532 | 5.044 | 10/10 |
| File secondary index | 5,000 | 2.933 | 2.493 | 1.18× | 3.963 | 3.456 | 10/10 |
| File primary key ranges | 5,000 | 2.807 | 2.384 | 1.18× | 4.001 | 3.434 | 10/10 |
| File aggregate | 5,000 | 4.669 | 2.522 | 1.85× | 4.903 | 4.366 | 10/10 |
| File numeric filter | 5,000 | 5.343 | 2.701 | 1.98× | 4.850 | 4.268 | 10/10 |
| File text filter | 5,000 | 6.866 | 2.824 | 2.43× | 5.365 | 5.054 | 10/10 |
| File group by | 5,000 | 4.813 | 3.205 | 1.50× | 6.740 | 7.205 | 10/10 |
| File inner join | 5,000 | 2.882 | 2.474 | 1.16× | 3.983 | 3.610 | 10/10 |
| File sort with limit | 5,000 | 3.847 | 2.682 | 1.43× | 4.810 | 4.267 | 10/10 |
| File top 3 per team | 5,000 | 5.328 | 2.543 | 2.10× | 5.924 | 4.741 | 10/10 |
| File filtered aggregate | 5,000 | 3.622 | 2.511 | 1.44× | 4.416 | 3.854 | 10/10 |
| File date bucketing | 5,000 | 3.907 | 2.410 | 1.62× | 3.789 | 3.513 | 10/10 |
| File json extraction | 5,000 | 4.814 | 2.572 | 1.87× | 4.629 | 4.008 | 10/10 |
| File reopen and key hit | 5,000 | 2.443 | 2.274 | 1.07× | 3.293 | 2.809 | 10/10 |
| Memory bulk insert | 20,000 | 17.069 | 8.081 | 2.11× | 15.733 | 15.120 | 10/10 |
| File bulk create | 20,000 | 25.539 | 16.977 | 1.50× | 16.067 | 15.343 | 1/10 |
| File bulk append | 20,000 | 15.978 | 11.614 | 1.38× | 6.691 | 5.813 | 0/10 |
| File small commits | 20,000 | 40.139 | 33.960 | 1.18× | 5.400 | 5.184 | 0/10 |
| File indexed update commit | 20,000 | 15.738 | 10.835 | 1.45× | 4.807 | 3.791 | 0/10 |
| File range delete commit | 20,000 | 15.138 | 11.367 | 1.33× | 4.444 | 3.874 | 0/10 |
| File update and delete rollback | 20,000 | 5.766 | 3.086 | 1.87× | 4.065 | 3.496 | 10/10 |
| File key hits and misses | 20,000 | 3.131 | 2.921 | 1.07× | 5.671 | 5.265 | 10/10 |
| File secondary index | 20,000 | 4.505 | 2.994 | 1.50× | 5.447 | 4.756 | 10/10 |
| File primary key ranges | 20,000 | 3.604 | 2.525 | 1.43× | 4.681 | 3.558 | 10/10 |
| File aggregate | 20,000 | 13.321 | 3.008 | 4.43× | 11.086 | 9.071 | 10/10 |
| File numeric filter | 20,000 | 14.784 | 3.779 | 3.91× | 9.775 | 8.810 | 10/10 |
| File text filter | 20,000 | 20.992 | 4.270 | 4.92× | 12.839 | 12.037 | 10/10 |
| File group by | 20,000 | 13.385 | 3.752 | 3.57× | 20.297 | 18.835 | 10/10 |
| File inner join | 20,000 | 2.990 | 2.535 | 1.18× | 3.766 | 3.561 | 10/10 |
| File sort with limit | 20,000 | 7.409 | 3.417 | 2.17× | 7.680 | 7.181 | 10/10 |
| File top 3 per team | 20,000 | 16.189 | 3.326 | 4.87× | 12.829 | 11.949 | 10/10 |
| File filtered aggregate | 20,000 | 7.403 | 3.198 | 2.31× | 7.879 | 7.667 | 10/10 |
| File date bucketing | 20,000 | 8.904 | 2.970 | 3.00× | 6.275 | 5.880 | 10/10 |
| File json extraction | 20,000 | 12.183 | 3.487 | 3.49× | 8.161 | 7.856 | 10/10 |
| File reopen and key hit | 20,000 | 2.434 | 2.354 | 1.03× | 2.849 | 2.868 | 10/10 |
| Memory bulk insert | 100,000 | 80.973 | 32.072 | 2.52× | 66.814 | 66.669 | 10/10 |
| File bulk create | 100,000 | 93.268 | 43.502 | 2.14× | 67.947 | 67.574 | 10/10 |
| File bulk append | 100,000 | 37.894 | 16.026 | 2.36× | 9.498 | 12.613 | 2/10 |
| File small commits | 100,000 | 77.593 | 40.982 | 1.89× | 5.784 | 5.724 | 0/10 |
| File indexed update commit | 100,000 | 36.597 | 15.321 | 2.39× | 5.704 | 5.713 | 0/10 |
| File range delete commit | 100,000 | 36.748 | 15.499 | 2.37× | 5.681 | 5.613 | 0/10 |
| File update and delete rollback | 100,000 | 22.285 | 5.598 | 3.98× | 4.675 | 4.589 | 0/10 |
| File key hits and misses | 100,000 | 3.612 | 3.149 | 1.15× | 6.205 | 5.979 | 10/10 |
| File secondary index | 100,000 | 13.026 | 5.367 | 2.43× | 13.391 | 13.009 | 10/10 |
| File primary key ranges | 100,000 | 3.368 | 2.765 | 1.22× | 4.195 | 3.927 | 10/10 |
| File aggregate | 100,000 | 68.944 | 6.005 | 11.48× | 35.953 | 34.268 | 10/10 |
| File numeric filter | 100,000 | 70.724 | 9.416 | 7.51× | 33.453 | 32.767 | 10/10 |
| File text filter | 100,000 | 113.210 | 11.989 | 9.44× | 48.636 | 47.918 | 10/10 |
| File group by | 100,000 | 60.118 | 9.013 | 6.67× | 94.508 | 93.541 | 10/10 |
| File inner join | 100,000 | 3.489 | 2.776 | 1.26× | 3.972 | 3.959 | 10/10 |
| File sort with limit | 100,000 | 32.447 | 7.657 | 4.24× | 23.560 | 23.668 | 10/10 |
| File top 3 per team | 100,000 | 102.746 | 6.771 | 15.17× | 51.859 | 51.625 | 10/10 |
| File filtered aggregate | 100,000 | 35.001 | 6.533 | 5.36× | 30.547 | 30.127 | 10/10 |
| File date bucketing | 100,000 | 40.506 | 5.887 | 6.88× | 20.126 | 19.612 | 10/10 |
| File json extraction | 100,000 | 58.289 | 8.250 | 7.07× | 29.090 | 29.309 | 10/10 |
| File reopen and key hit | 100,000 | 2.863 | 2.548 | 1.12× | 3.297 | 3.261 | 10/10 |

## In-memory SQL time

Blood's median fell in 71 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.321 | 0.261 | 1.23× | 0.415 | 0.412 | 10/10 |
| Secondary index | 1,000 | 0.060 | 0.049 | 1.23× | 0.080 | 0.081 | 10/10 |
| Primary key ranges | 1,000 | 0.217 | 0.115 | 1.89× | 0.173 | 0.175 | 10/10 |
| Aggregate | 1,000 | 0.304 | 0.038 | 8.02× | 0.245 | 0.246 | 10/10 |
| Numeric filter | 1,000 | 0.444 | 0.060 | 7.36× | 0.267 | 0.265 | 10/10 |
| Text filter | 1,000 | 0.755 | 0.086 | 8.82× | 0.384 | 0.382 | 10/10 |
| Group by | 1,000 | 0.371 | 0.116 | 3.20× | 0.596 | 0.613 | 10/10 |
| Inner join | 1,000 | 0.314 | 0.135 | 2.33× | 0.241 | 0.242 | 10/10 |
| Sort with limit | 1,000 | 0.287 | 0.092 | 3.11× | 0.371 | 0.349 | 10/10 |
| Top 3 per team | 1,000 | 0.384 | 0.060 | 6.39× | 0.371 | 0.368 | 10/10 |
| Filtered aggregate | 1,000 | 0.128 | 0.047 | 2.71× | 0.188 | 0.187 | 10/10 |
| Date bucketing | 1,000 | 0.180 | 0.028 | 6.48× | 0.135 | 0.132 | 10/10 |
| JSON extraction | 1,000 | 0.337 | 0.036 | 9.45× | 0.216 | 0.214 | 10/10 |
| Bulk append | 1,000 | 0.140 | 0.053 | 2.64× | 0.131 | 0.134 | 10/10 |
| Small commits | 1,000 | 0.031 | 0.032 | 0.97× | 0.033 | 0.035 | 8/10 |
| Indexed update commit | 1,000 | 0.042 | 0.034 | 1.22× | 0.069 | 0.070 | 10/10 |
| Range delete commit | 1,000 | 0.029 | 0.022 | 1.33× | 0.036 | 0.037 | 10/10 |
| Update and delete rollback | 1,000 | 0.049 | 0.028 | 1.72× | 0.036 | 0.031 | 8/10 |
| Key hits and misses | 5,000 | 0.345 | 0.259 | 1.33× | 0.434 | 0.439 | 10/10 |
| Secondary index | 5,000 | 0.172 | 0.084 | 2.06× | 0.241 | 0.247 | 10/10 |
| Primary key ranges | 5,000 | 0.233 | 0.112 | 2.08× | 0.180 | 0.196 | 10/10 |
| Aggregate | 5,000 | 1.586 | 0.092 | 17.28× | 1.270 | 1.302 | 10/10 |
| Numeric filter | 5,000 | 2.311 | 0.174 | 13.31× | 1.329 | 1.329 | 10/10 |
| Text filter | 5,000 | 3.818 | 0.296 | 12.91× | 1.917 | 1.907 | 10/10 |
| Group by | 5,000 | 1.641 | 0.326 | 5.04× | 3.166 | 3.159 | 10/10 |
| Inner join | 5,000 | 0.332 | 0.133 | 2.50× | 0.251 | 0.256 | 10/10 |
| Sort with limit | 5,000 | 0.731 | 0.161 | 4.55× | 1.143 | 1.146 | 10/10 |
| Top 3 per team | 5,000 | 2.065 | 0.120 | 17.16× | 1.861 | 1.855 | 10/10 |
| Filtered aggregate | 5,000 | 0.527 | 0.103 | 5.14× | 0.918 | 0.924 | 10/10 |
| Date bucketing | 5,000 | 0.890 | 0.061 | 14.58× | 0.638 | 0.640 | 10/10 |
| JSON extraction | 5,000 | 1.721 | 0.106 | 16.21× | 1.068 | 1.067 | 10/10 |
| Bulk append | 5,000 | 0.189 | 0.046 | 4.09× | 0.171 | 0.169 | 10/10 |
| Small commits | 5,000 | 0.068 | 0.038 | 1.79× | 0.045 | 0.048 | 10/10 |
| Indexed update commit | 5,000 | 0.088 | 0.059 | 1.48× | 0.141 | 0.142 | 10/10 |
| Range delete commit | 5,000 | 0.065 | 0.035 | 1.85× | 0.066 | 0.075 | 10/10 |
| Update and delete rollback | 5,000 | 0.083 | 0.030 | 2.77× | 0.040 | 0.038 | 8/10 |
| Key hits and misses | 20,000 | 0.373 | 0.280 | 1.33× | 0.467 | 0.471 | 10/10 |
| Secondary index | 20,000 | 0.754 | 0.250 | 3.02× | 0.972 | 0.988 | 10/10 |
| Primary key ranges | 20,000 | 0.244 | 0.116 | 2.10× | 0.202 | 0.202 | 10/10 |
| Aggregate | 20,000 | 6.338 | 0.337 | 18.83× | 5.064 | 5.048 | 10/10 |
| Numeric filter | 20,000 | 9.200 | 0.667 | 13.79× | 5.248 | 5.373 | 10/10 |
| Text filter | 20,000 | 15.335 | 1.193 | 12.85× | 7.735 | 7.742 | 10/10 |
| Group by | 20,000 | 6.818 | 1.143 | 5.96× | 14.755 | 14.713 | 10/10 |
| Inner join | 20,000 | 0.357 | 0.141 | 2.52× | 0.272 | 0.268 | 10/10 |
| Sort with limit | 20,000 | 2.181 | 0.386 | 5.65× | 3.866 | 3.812 | 10/10 |
| Top 3 per team | 20,000 | 9.236 | 0.391 | 23.61× | 7.718 | 7.726 | 10/10 |
| Filtered aggregate | 20,000 | 2.195 | 0.352 | 6.24× | 4.205 | 4.276 | 10/10 |
| Date bucketing | 20,000 | 3.614 | 0.218 | 16.56× | 2.652 | 2.647 | 10/10 |
| JSON extraction | 20,000 | 6.973 | 0.402 | 17.33× | 4.416 | 4.319 | 10/10 |
| Bulk append | 20,000 | 0.312 | 0.052 | 6.04× | 0.263 | 0.266 | 10/10 |
| Small commits | 20,000 | 0.209 | 0.033 | 6.24× | 0.066 | 0.057 | 10/10 |
| Indexed update commit | 20,000 | 0.152 | 0.065 | 2.36× | 0.167 | 0.166 | 10/10 |
| Range delete commit | 20,000 | 0.189 | 0.047 | 4.01× | 0.110 | 0.092 | 10/10 |
| Update and delete rollback | 20,000 | 0.254 | 0.034 | 7.43× | 0.050 | 0.048 | 10/10 |
| Key hits and misses | 100,000 | 0.480 | 0.317 | 1.51× | 0.491 | 0.489 | 10/10 |
| Secondary index | 100,000 | 8.392 | 2.207 | 3.80× | 5.199 | 5.214 | 10/10 |
| Primary key ranges | 100,000 | 0.292 | 0.151 | 1.93× | 0.211 | 0.212 | 10/10 |
| Aggregate | 100,000 | 40.968 | 4.269 | 9.60× | 25.734 | 25.863 | 10/10 |
| Numeric filter | 100,000 | 46.590 | 5.729 | 8.13× | 26.841 | 26.831 | 10/10 |
| Text filter | 100,000 | 92.497 | 10.980 | 8.42× | 38.725 | 38.995 | 10/10 |
| Group by | 100,000 | 36.693 | 10.252 | 3.58× | 85.832 | 85.796 | 10/10 |
| Inner join | 100,000 | 0.372 | 0.153 | 2.43× | 0.271 | 0.272 | 10/10 |
| Sort with limit | 100,000 | 10.493 | 3.320 | 3.16× | 18.105 | 18.145 | 10/10 |
| Top 3 per team | 100,000 | 80.491 | 3.007 | 26.76× | 42.566 | 42.642 | 10/10 |
| Filtered aggregate | 100,000 | 11.603 | 4.275 | 2.71× | 24.331 | 24.355 | 10/10 |
| Date bucketing | 100,000 | 18.699 | 1.958 | 9.55× | 13.784 | 13.801 | 10/10 |
| JSON extraction | 100,000 | 34.963 | 2.498 | 14.00× | 21.748 | 21.865 | 10/10 |
| Bulk append | 100,000 | 1.121 | 0.393 | 2.85× | 0.632 | 0.643 | 10/10 |
| Small commits | 100,000 | 0.855 | 0.050 | 17.21× | 0.067 | 0.062 | 10/10 |
| Indexed update commit | 100,000 | 0.532 | 0.108 | 4.94× | 0.222 | 0.214 | 10/10 |
| Range delete commit | 100,000 | 0.873 | 0.118 | 7.40× | 0.145 | 0.142 | 10/10 |
| Update and delete rollback | 100,000 | 1.385 | 0.052 | 26.61× | 0.059 | 0.064 | 10/10 |
