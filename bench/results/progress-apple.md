# Blood performance across revisions

Earlier build `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current build `49330a482b7b37bcd42e75beaf8453ddb56331c5`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 76 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.224 | 2.151 | 1.03× | 2.765 | 2.747 | 10/10 |
| Memory bulk insert | 1,000 | 2.814 | 2.485 | 1.13× | 3.418 | 3.378 | 10/10 |
| File bulk create | 1,000 | 10.651 | 10.405 | 1.02× | 3.659 | 3.850 | 0/10 |
| File bulk append | 1,000 | 10.488 | 10.255 | 1.02× | 3.418 | 3.630 | 0/10 |
| File small commits | 1,000 | 34.703 | 33.348 | 1.04× | 4.858 | 4.655 | 0/10 |
| File indexed update commit | 1,000 | 10.780 | 10.144 | 1.06× | 3.513 | 3.282 | 0/10 |
| File range delete commit | 1,000 | 10.335 | 10.394 | 0.99× | 3.165 | 3.250 | 0/10 |
| File update and delete rollback | 1,000 | 2.652 | 2.446 | 1.08× | 3.595 | 3.048 | 10/10 |
| File key hits and misses | 1,000 | 3.007 | 2.825 | 1.06× | 5.406 | 5.349 | 10/10 |
| File secondary index | 1,000 | 2.410 | 2.545 | 0.95× | 3.276 | 3.271 | 10/10 |
| File primary key ranges | 1,000 | 2.574 | 2.462 | 1.05× | 3.463 | 3.589 | 10/10 |
| File aggregate | 1,000 | 3.025 | 2.414 | 1.25× | 3.579 | 3.411 | 10/10 |
| File numeric filter | 1,000 | 2.910 | 2.484 | 1.17× | 3.477 | 3.278 | 10/10 |
| File text filter | 1,000 | 3.229 | 2.501 | 1.29× | 3.578 | 3.553 | 10/10 |
| File group by | 1,000 | 2.875 | 2.569 | 1.12× | 4.261 | 3.858 | 10/10 |
| File inner join | 1,000 | 2.807 | 2.472 | 1.14× | 4.164 | 3.668 | 10/10 |
| File sort with limit | 1,000 | 2.748 | 2.533 | 1.08× | 3.778 | 3.403 | 10/10 |
| File top 3 per team | 1,000 | 2.871 | 2.495 | 1.15× | 3.827 | 3.358 | 10/10 |
| File filtered aggregate | 1,000 | 2.643 | 2.667 | 0.99× | 3.551 | 3.669 | 10/10 |
| File date bucketing | 1,000 | 2.701 | 2.970 | 0.91× | 3.388 | 3.526 | 10/10 |
| File json extraction | 1,000 | 2.766 | 2.825 | 0.98× | 3.452 | 3.989 | 10/10 |
| File reopen and key hit | 1,000 | 2.232 | 2.391 | 0.93× | 2.873 | 2.998 | 10/10 |
| Memory bulk insert | 5,000 | 5.880 | 3.568 | 1.65× | 6.439 | 5.723 | 10/10 |
| File bulk create | 5,000 | 13.401 | 12.279 | 1.09× | 6.440 | 6.219 | 0/10 |
| File bulk append | 5,000 | 11.675 | 10.311 | 1.13× | 3.614 | 3.655 | 0/10 |
| File small commits | 5,000 | 34.224 | 33.453 | 1.02× | 4.726 | 4.682 | 0/10 |
| File indexed update commit | 5,000 | 11.056 | 10.630 | 1.04× | 3.553 | 3.751 | 0/10 |
| File range delete commit | 5,000 | 11.319 | 10.456 | 1.08× | 3.775 | 3.771 | 0/10 |
| File update and delete rollback | 5,000 | 3.203 | 2.568 | 1.25× | 3.671 | 3.463 | 10/10 |
| File key hits and misses | 5,000 | 2.953 | 2.974 | 0.99× | 5.532 | 5.665 | 10/10 |
| File secondary index | 5,000 | 2.933 | 2.710 | 1.08× | 3.963 | 3.853 | 10/10 |
| File primary key ranges | 5,000 | 2.807 | 2.573 | 1.09× | 4.001 | 3.704 | 10/10 |
| File aggregate | 5,000 | 4.669 | 2.599 | 1.80× | 4.903 | 4.554 | 10/10 |
| File numeric filter | 5,000 | 5.343 | 2.772 | 1.93× | 4.850 | 4.416 | 10/10 |
| File text filter | 5,000 | 6.866 | 2.818 | 2.44× | 5.365 | 5.253 | 10/10 |
| File group by | 5,000 | 4.813 | 2.795 | 1.72× | 6.740 | 6.341 | 10/10 |
| File inner join | 5,000 | 2.882 | 2.573 | 1.12× | 3.983 | 3.684 | 10/10 |
| File sort with limit | 5,000 | 3.847 | 2.683 | 1.43× | 4.810 | 4.283 | 10/10 |
| File top 3 per team | 5,000 | 5.328 | 2.580 | 2.06× | 5.924 | 5.118 | 10/10 |
| File filtered aggregate | 5,000 | 3.622 | 2.580 | 1.40× | 4.416 | 4.060 | 10/10 |
| File date bucketing | 5,000 | 3.907 | 2.496 | 1.57× | 3.789 | 3.692 | 10/10 |
| File json extraction | 5,000 | 4.814 | 2.656 | 1.81× | 4.629 | 4.265 | 10/10 |
| File reopen and key hit | 5,000 | 2.443 | 2.446 | 1.00× | 3.293 | 2.968 | 10/10 |
| Memory bulk insert | 20,000 | 17.069 | 7.920 | 2.16× | 15.733 | 14.632 | 10/10 |
| File bulk create | 20,000 | 25.539 | 17.110 | 1.49× | 16.067 | 16.246 | 4/10 |
| File bulk append | 20,000 | 15.978 | 11.846 | 1.35× | 6.691 | 6.542 | 0/10 |
| File small commits | 20,000 | 40.139 | 37.086 | 1.08× | 5.400 | 5.290 | 0/10 |
| File indexed update commit | 20,000 | 15.738 | 11.521 | 1.37× | 4.807 | 4.228 | 0/10 |
| File range delete commit | 20,000 | 15.138 | 11.951 | 1.27× | 4.444 | 4.279 | 0/10 |
| File update and delete rollback | 20,000 | 5.766 | 2.674 | 2.16× | 4.065 | 3.860 | 10/10 |
| File key hits and misses | 20,000 | 3.131 | 3.096 | 1.01× | 5.671 | 5.948 | 10/10 |
| File secondary index | 20,000 | 4.505 | 3.214 | 1.40× | 5.447 | 5.382 | 10/10 |
| File primary key ranges | 20,000 | 3.604 | 2.862 | 1.26× | 4.681 | 4.119 | 10/10 |
| File aggregate | 20,000 | 13.321 | 3.179 | 4.19× | 11.086 | 9.818 | 10/10 |
| File numeric filter | 20,000 | 14.784 | 3.712 | 3.98× | 9.775 | 8.944 | 10/10 |
| File text filter | 20,000 | 20.992 | 4.303 | 4.88× | 12.839 | 12.130 | 10/10 |
| File group by | 20,000 | 13.385 | 3.769 | 3.55× | 20.297 | 18.776 | 10/10 |
| File inner join | 20,000 | 2.990 | 2.573 | 1.16× | 3.766 | 3.846 | 10/10 |
| File sort with limit | 20,000 | 7.409 | 3.448 | 2.15× | 7.680 | 7.742 | 10/10 |
| File top 3 per team | 20,000 | 16.189 | 4.017 | 4.03× | 12.829 | 12.941 | 10/10 |
| File filtered aggregate | 20,000 | 7.403 | 3.694 | 2.00× | 7.879 | 8.710 | 10/10 |
| File date bucketing | 20,000 | 8.904 | 3.127 | 2.85× | 6.275 | 6.186 | 10/10 |
| File json extraction | 20,000 | 12.183 | 3.448 | 3.53× | 8.161 | 8.299 | 10/10 |
| File reopen and key hit | 20,000 | 2.434 | 2.449 | 0.99× | 2.849 | 3.077 | 10/10 |
| Memory bulk insert | 100,000 | 80.973 | 31.707 | 2.55× | 66.814 | 66.219 | 10/10 |
| File bulk create | 100,000 | 93.268 | 43.635 | 2.14× | 67.947 | 67.298 | 10/10 |
| File bulk append | 100,000 | 37.894 | 16.835 | 2.25× | 9.498 | 11.251 | 2/10 |
| File small commits | 100,000 | 77.593 | 43.912 | 1.77× | 5.784 | 5.876 | 0/10 |
| File indexed update commit | 100,000 | 36.597 | 16.165 | 2.26× | 5.704 | 6.162 | 0/10 |
| File range delete commit | 100,000 | 36.748 | 16.043 | 2.29× | 5.681 | 5.830 | 0/10 |
| File update and delete rollback | 100,000 | 22.285 | 3.564 | 6.25× | 4.675 | 4.925 | 10/10 |
| File key hits and misses | 100,000 | 3.612 | 3.373 | 1.07× | 6.205 | 6.262 | 10/10 |
| File secondary index | 100,000 | 13.026 | 5.529 | 2.36× | 13.391 | 13.477 | 10/10 |
| File primary key ranges | 100,000 | 3.368 | 2.924 | 1.15× | 4.195 | 4.419 | 10/10 |
| File aggregate | 100,000 | 68.944 | 6.411 | 10.75× | 35.953 | 35.716 | 10/10 |
| File numeric filter | 100,000 | 70.724 | 9.360 | 7.56× | 33.453 | 32.865 | 10/10 |
| File text filter | 100,000 | 113.210 | 11.997 | 9.44× | 48.636 | 47.894 | 10/10 |
| File group by | 100,000 | 60.118 | 8.895 | 6.76× | 94.508 | 93.173 | 10/10 |
| File inner join | 100,000 | 3.489 | 2.993 | 1.17× | 3.972 | 4.510 | 10/10 |
| File sort with limit | 100,000 | 32.447 | 6.394 | 5.07× | 23.560 | 23.983 | 10/10 |
| File top 3 per team | 100,000 | 102.746 | 6.145 | 16.72× | 51.859 | 51.299 | 10/10 |
| File filtered aggregate | 100,000 | 35.001 | 6.454 | 5.42× | 30.547 | 30.072 | 10/10 |
| File date bucketing | 100,000 | 40.506 | 5.492 | 7.38× | 20.126 | 19.614 | 10/10 |
| File json extraction | 100,000 | 58.289 | 7.603 | 7.67× | 29.090 | 28.720 | 10/10 |
| File reopen and key hit | 100,000 | 2.863 | 2.670 | 1.07× | 3.297 | 3.552 | 10/10 |

## In-memory SQL time

Blood's median fell in 70 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.321 | 0.267 | 1.20× | 0.415 | 0.425 | 10/10 |
| Secondary index | 1,000 | 0.060 | 0.051 | 1.18× | 0.080 | 0.081 | 10/10 |
| Primary key ranges | 1,000 | 0.217 | 0.116 | 1.87× | 0.173 | 0.173 | 10/10 |
| Aggregate | 1,000 | 0.304 | 0.038 | 8.09× | 0.245 | 0.244 | 10/10 |
| Numeric filter | 1,000 | 0.444 | 0.061 | 7.30× | 0.267 | 0.263 | 10/10 |
| Text filter | 1,000 | 0.755 | 0.085 | 8.92× | 0.384 | 0.379 | 10/10 |
| Group by | 1,000 | 0.371 | 0.121 | 3.08× | 0.596 | 0.601 | 10/10 |
| Inner join | 1,000 | 0.314 | 0.138 | 2.28× | 0.241 | 0.241 | 10/10 |
| Sort with limit | 1,000 | 0.287 | 0.090 | 3.20× | 0.371 | 0.366 | 10/10 |
| Top 3 per team | 1,000 | 0.384 | 0.060 | 6.34× | 0.371 | 0.371 | 10/10 |
| Filtered aggregate | 1,000 | 0.128 | 0.049 | 2.60× | 0.188 | 0.186 | 10/10 |
| Date bucketing | 1,000 | 0.180 | 0.033 | 5.50× | 0.135 | 0.134 | 10/10 |
| JSON extraction | 1,000 | 0.337 | 0.034 | 10.03× | 0.216 | 0.220 | 10/10 |
| Bulk append | 1,000 | 0.140 | 0.054 | 2.59× | 0.131 | 0.137 | 10/10 |
| Small commits | 1,000 | 0.031 | 0.032 | 0.96× | 0.033 | 0.040 | 10/10 |
| Indexed update commit | 1,000 | 0.042 | 0.043 | 0.96× | 0.069 | 0.072 | 10/10 |
| Range delete commit | 1,000 | 0.029 | 0.027 | 1.05× | 0.036 | 0.041 | 10/10 |
| Update and delete rollback | 1,000 | 0.049 | 0.030 | 1.62× | 0.036 | 0.032 | 7/10 |
| Key hits and misses | 5,000 | 0.345 | 0.265 | 1.30× | 0.434 | 0.437 | 10/10 |
| Secondary index | 5,000 | 0.172 | 0.082 | 2.10× | 0.241 | 0.241 | 10/10 |
| Primary key ranges | 5,000 | 0.233 | 0.114 | 2.05× | 0.180 | 0.182 | 10/10 |
| Aggregate | 5,000 | 1.586 | 0.093 | 17.08× | 1.270 | 1.254 | 10/10 |
| Numeric filter | 5,000 | 2.311 | 0.175 | 13.21× | 1.329 | 1.294 | 10/10 |
| Text filter | 5,000 | 3.818 | 0.296 | 12.91× | 1.917 | 1.885 | 10/10 |
| Group by | 5,000 | 1.641 | 0.311 | 5.28× | 3.166 | 3.116 | 10/10 |
| Inner join | 5,000 | 0.332 | 0.135 | 2.45× | 0.251 | 0.254 | 10/10 |
| Sort with limit | 5,000 | 0.731 | 0.163 | 4.49× | 1.143 | 1.139 | 10/10 |
| Top 3 per team | 5,000 | 2.065 | 0.118 | 17.49× | 1.861 | 1.823 | 10/10 |
| Filtered aggregate | 5,000 | 0.527 | 0.101 | 5.24× | 0.918 | 0.916 | 10/10 |
| Date bucketing | 5,000 | 0.890 | 0.063 | 14.20× | 0.638 | 0.626 | 10/10 |
| JSON extraction | 5,000 | 1.721 | 0.104 | 16.57× | 1.068 | 1.048 | 10/10 |
| Bulk append | 5,000 | 0.189 | 0.047 | 4.04× | 0.171 | 0.168 | 10/10 |
| Small commits | 5,000 | 0.068 | 0.030 | 2.30× | 0.045 | 0.043 | 10/10 |
| Indexed update commit | 5,000 | 0.088 | 0.048 | 1.81× | 0.141 | 0.136 | 10/10 |
| Range delete commit | 5,000 | 0.065 | 0.028 | 2.31× | 0.066 | 0.071 | 10/10 |
| Update and delete rollback | 5,000 | 0.083 | 0.030 | 2.74× | 0.040 | 0.040 | 10/10 |
| Key hits and misses | 20,000 | 0.373 | 0.266 | 1.40× | 0.467 | 0.460 | 10/10 |
| Secondary index | 20,000 | 0.754 | 0.237 | 3.18× | 0.972 | 0.968 | 10/10 |
| Primary key ranges | 20,000 | 0.244 | 0.118 | 2.08× | 0.202 | 0.200 | 10/10 |
| Aggregate | 20,000 | 6.338 | 0.326 | 19.46× | 5.064 | 5.037 | 10/10 |
| Numeric filter | 20,000 | 9.200 | 0.637 | 14.45× | 5.248 | 5.311 | 10/10 |
| Text filter | 20,000 | 15.335 | 1.171 | 13.09× | 7.735 | 7.596 | 10/10 |
| Group by | 20,000 | 6.818 | 1.178 | 5.79× | 14.755 | 14.526 | 10/10 |
| Inner join | 20,000 | 0.357 | 0.137 | 2.60× | 0.272 | 0.258 | 10/10 |
| Sort with limit | 20,000 | 2.181 | 0.367 | 5.94× | 3.866 | 3.767 | 10/10 |
| Top 3 per team | 20,000 | 9.236 | 0.365 | 25.34× | 7.718 | 7.637 | 10/10 |
| Filtered aggregate | 20,000 | 2.195 | 0.338 | 6.49× | 4.205 | 4.181 | 10/10 |
| Date bucketing | 20,000 | 3.614 | 0.215 | 16.82× | 2.652 | 2.639 | 10/10 |
| JSON extraction | 20,000 | 6.973 | 0.393 | 17.75× | 4.416 | 4.285 | 10/10 |
| Bulk append | 20,000 | 0.312 | 0.052 | 6.05× | 0.263 | 0.267 | 10/10 |
| Small commits | 20,000 | 0.209 | 0.036 | 5.75× | 0.066 | 0.060 | 10/10 |
| Indexed update commit | 20,000 | 0.152 | 0.059 | 2.58× | 0.167 | 0.160 | 10/10 |
| Range delete commit | 20,000 | 0.189 | 0.043 | 4.35× | 0.110 | 0.094 | 10/10 |
| Update and delete rollback | 20,000 | 0.254 | 0.038 | 6.70× | 0.050 | 0.049 | 10/10 |
| Key hits and misses | 100,000 | 0.480 | 0.302 | 1.59× | 0.491 | 0.481 | 10/10 |
| Secondary index | 100,000 | 8.392 | 2.393 | 3.51× | 5.199 | 5.138 | 10/10 |
| Primary key ranges | 100,000 | 0.292 | 0.152 | 1.92× | 0.211 | 0.206 | 10/10 |
| Aggregate | 100,000 | 40.968 | 4.253 | 9.63× | 25.734 | 25.890 | 10/10 |
| Numeric filter | 100,000 | 46.590 | 5.708 | 8.16× | 26.841 | 26.386 | 10/10 |
| Text filter | 100,000 | 92.497 | 11.208 | 8.25× | 38.725 | 38.351 | 10/10 |
| Group by | 100,000 | 36.693 | 10.368 | 3.54× | 85.832 | 85.359 | 10/10 |
| Inner join | 100,000 | 0.372 | 0.152 | 2.45× | 0.271 | 0.266 | 10/10 |
| Sort with limit | 100,000 | 10.493 | 2.873 | 3.65× | 18.105 | 17.809 | 10/10 |
| Top 3 per team | 100,000 | 80.491 | 3.060 | 26.30× | 42.566 | 42.421 | 10/10 |
| Filtered aggregate | 100,000 | 11.603 | 3.639 | 3.19× | 24.331 | 23.943 | 10/10 |
| Date bucketing | 100,000 | 18.699 | 1.908 | 9.80× | 13.784 | 13.675 | 10/10 |
| JSON extraction | 100,000 | 34.963 | 2.383 | 14.67× | 21.748 | 21.453 | 10/10 |
| Bulk append | 100,000 | 1.121 | 0.378 | 2.97× | 0.632 | 0.651 | 10/10 |
| Small commits | 100,000 | 0.855 | 0.045 | 18.90× | 0.067 | 0.060 | 10/10 |
| Indexed update commit | 100,000 | 0.532 | 0.093 | 5.74× | 0.222 | 0.215 | 10/10 |
| Range delete commit | 100,000 | 0.873 | 0.133 | 6.54× | 0.145 | 0.144 | 9/10 |
| Update and delete rollback | 100,000 | 1.385 | 0.049 | 28.20× | 0.059 | 0.060 | 10/10 |
