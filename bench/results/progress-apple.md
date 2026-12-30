# Blood performance across revisions

Earlier build `fb1f45d9a2fd9f26d9f2ee8c9688ad8038c0c92a` and current build `d6acbda205e1489e8417c089d5a8c1301fb5a38f`.
The two runs used the same Blood compiler, fixtures, SQL, checked outputs and SQLite binaries. The timings are milliseconds per batch. Both runs include their own SQLite measurements so changes in machine load are visible.

The change column divides the earlier Blood median by the current Blood median. A ratio above 1 means the current build took less time. The final column counts measured pairs in the current run where Blood took less time than SQLite. Small differences may be noise.

## CLI wall time

Blood's median fell in 79 of 85 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.224 | 2.160 | 1.03× | 2.765 | 2.762 | 10/10 |
| Memory bulk insert | 1,000 | 2.814 | 2.403 | 1.17× | 3.418 | 3.312 | 10/10 |
| File bulk create | 1,000 | 10.651 | 10.550 | 1.01× | 3.659 | 3.762 | 0/10 |
| File bulk append | 1,000 | 10.488 | 10.029 | 1.05× | 3.418 | 3.317 | 0/10 |
| File small commits | 1,000 | 34.703 | 33.602 | 1.03× | 4.858 | 4.402 | 0/10 |
| File indexed update commit | 1,000 | 10.780 | 10.761 | 1.00× | 3.513 | 3.172 | 0/10 |
| File range delete commit | 1,000 | 10.335 | 10.088 | 1.02× | 3.165 | 3.056 | 0/10 |
| File update and delete rollback | 1,000 | 2.652 | 2.456 | 1.08× | 3.595 | 3.148 | 10/10 |
| File key hits and misses | 1,000 | 3.007 | 2.784 | 1.08× | 5.406 | 4.924 | 10/10 |
| File secondary index | 1,000 | 2.410 | 2.498 | 0.96× | 3.276 | 3.449 | 10/10 |
| File primary key ranges | 1,000 | 2.574 | 2.511 | 1.03× | 3.463 | 3.541 | 10/10 |
| File aggregate | 1,000 | 3.025 | 2.298 | 1.32× | 3.579 | 3.212 | 10/10 |
| File numeric filter | 1,000 | 2.910 | 2.431 | 1.20× | 3.477 | 3.249 | 10/10 |
| File text filter | 1,000 | 3.229 | 3.497 | 0.92× | 3.578 | 4.903 | 10/10 |
| File group by | 1,000 | 2.875 | 3.614 | 0.80× | 4.261 | 5.367 | 10/10 |
| File inner join | 1,000 | 2.807 | 13.652 | 0.21× | 4.164 | 16.469 | 7/10 |
| File sort with limit | 1,000 | 2.748 | 3.027 | 0.91× | 3.778 | 4.301 | 10/10 |
| File top 3 per team | 1,000 | 2.871 | 2.521 | 1.14× | 3.827 | 3.523 | 10/10 |
| File filtered aggregate | 1,000 | 2.643 | 2.410 | 1.10× | 3.551 | 3.114 | 10/10 |
| File date bucketing | 1,000 | 2.701 | 2.409 | 1.12× | 3.388 | 3.215 | 10/10 |
| File json extraction | 1,000 | 2.766 | 2.433 | 1.14× | 3.452 | 3.146 | 10/10 |
| File reopen and key hit | 1,000 | 2.232 | 2.450 | 0.91× | 2.873 | 2.995 | 10/10 |
| Memory bulk insert | 5,000 | 5.880 | 3.983 | 1.48× | 6.439 | 6.740 | 10/10 |
| File bulk create | 5,000 | 13.401 | 11.287 | 1.19× | 6.440 | 6.014 | 0/10 |
| File bulk append | 5,000 | 11.675 | 10.389 | 1.12× | 3.614 | 3.589 | 0/10 |
| File small commits | 5,000 | 34.224 | 33.729 | 1.01× | 4.726 | 4.486 | 0/10 |
| File indexed update commit | 5,000 | 11.056 | 10.630 | 1.04× | 3.553 | 3.597 | 0/10 |
| File range delete commit | 5,000 | 11.319 | 11.001 | 1.03× | 3.775 | 4.138 | 0/10 |
| File update and delete rollback | 5,000 | 3.203 | 2.651 | 1.21× | 3.671 | 3.237 | 10/10 |
| File key hits and misses | 5,000 | 2.953 | 2.860 | 1.03× | 5.532 | 5.276 | 10/10 |
| File secondary index | 5,000 | 2.933 | 2.684 | 1.09× | 3.963 | 3.578 | 10/10 |
| File primary key ranges | 5,000 | 2.807 | 2.660 | 1.06× | 4.001 | 3.653 | 10/10 |
| File aggregate | 5,000 | 4.669 | 2.517 | 1.86× | 4.903 | 4.489 | 10/10 |
| File numeric filter | 5,000 | 5.343 | 2.675 | 2.00× | 4.850 | 4.294 | 10/10 |
| File text filter | 5,000 | 6.866 | 2.803 | 2.45× | 5.365 | 5.133 | 10/10 |
| File group by | 5,000 | 4.813 | 2.721 | 1.77× | 6.740 | 6.220 | 10/10 |
| File inner join | 5,000 | 2.882 | 2.613 | 1.10× | 3.983 | 3.672 | 10/10 |
| File sort with limit | 5,000 | 3.847 | 2.665 | 1.44× | 4.810 | 4.287 | 10/10 |
| File top 3 per team | 5,000 | 5.328 | 2.620 | 2.03× | 5.924 | 4.977 | 10/10 |
| File filtered aggregate | 5,000 | 3.622 | 2.540 | 1.43× | 4.416 | 3.933 | 10/10 |
| File date bucketing | 5,000 | 3.907 | 2.481 | 1.57× | 3.789 | 3.542 | 10/10 |
| File json extraction | 5,000 | 4.814 | 2.583 | 1.86× | 4.629 | 3.995 | 10/10 |
| File reopen and key hit | 5,000 | 2.443 | 2.278 | 1.07× | 3.293 | 2.776 | 10/10 |
| Memory bulk insert | 20,000 | 17.069 | 7.837 | 2.18× | 15.733 | 14.848 | 10/10 |
| File bulk create | 20,000 | 25.539 | 16.939 | 1.51× | 16.067 | 15.146 | 0/10 |
| File bulk append | 20,000 | 15.978 | 11.624 | 1.37× | 6.691 | 5.724 | 0/10 |
| File small commits | 20,000 | 40.139 | 35.028 | 1.15× | 5.400 | 4.564 | 0/10 |
| File indexed update commit | 20,000 | 15.738 | 11.065 | 1.42× | 4.807 | 4.048 | 0/10 |
| File range delete commit | 20,000 | 15.138 | 10.947 | 1.38× | 4.444 | 3.903 | 0/10 |
| File update and delete rollback | 20,000 | 5.766 | 3.249 | 1.77× | 4.065 | 3.561 | 8/10 |
| File key hits and misses | 20,000 | 3.131 | 3.007 | 1.04× | 5.671 | 5.540 | 10/10 |
| File secondary index | 20,000 | 4.505 | 3.642 | 1.24× | 5.447 | 5.070 | 10/10 |
| File primary key ranges | 20,000 | 3.604 | 2.774 | 1.30× | 4.681 | 3.668 | 10/10 |
| File aggregate | 20,000 | 13.321 | 3.149 | 4.23× | 11.086 | 9.081 | 10/10 |
| File numeric filter | 20,000 | 14.784 | 3.892 | 3.80× | 9.775 | 8.626 | 10/10 |
| File text filter | 20,000 | 20.992 | 4.335 | 4.84× | 12.839 | 11.788 | 10/10 |
| File group by | 20,000 | 13.385 | 4.017 | 3.33× | 20.297 | 18.748 | 10/10 |
| File inner join | 20,000 | 2.990 | 2.696 | 1.11× | 3.766 | 3.624 | 10/10 |
| File sort with limit | 20,000 | 7.409 | 3.873 | 1.91× | 7.680 | 8.065 | 10/10 |
| File top 3 per team | 20,000 | 16.189 | 3.349 | 4.83× | 12.829 | 11.523 | 10/10 |
| File filtered aggregate | 20,000 | 7.403 | 3.266 | 2.27× | 7.879 | 7.521 | 10/10 |
| File date bucketing | 20,000 | 8.904 | 3.153 | 2.82× | 6.275 | 6.093 | 10/10 |
| File json extraction | 20,000 | 12.183 | 3.681 | 3.31× | 8.161 | 8.088 | 10/10 |
| File reopen and key hit | 20,000 | 2.434 | 2.397 | 1.02× | 2.849 | 3.027 | 9/10 |
| Memory bulk insert | 100,000 | 80.973 | 31.513 | 2.57× | 66.814 | 65.160 | 10/10 |
| File bulk create | 100,000 | 93.268 | 46.643 | 2.00× | 67.947 | 68.238 | 10/10 |
| File bulk append | 100,000 | 37.894 | 17.021 | 2.23× | 9.498 | 9.108 | 1/10 |
| File small commits | 100,000 | 77.593 | 47.003 | 1.65× | 5.784 | 5.949 | 0/10 |
| File indexed update commit | 100,000 | 36.597 | 17.333 | 2.11× | 5.704 | 5.905 | 0/10 |
| File range delete commit | 100,000 | 36.748 | 17.545 | 2.09× | 5.681 | 5.827 | 0/10 |
| File update and delete rollback | 100,000 | 22.285 | 6.998 | 3.18× | 4.675 | 4.877 | 0/10 |
| File key hits and misses | 100,000 | 3.612 | 3.197 | 1.13× | 6.205 | 5.923 | 10/10 |
| File secondary index | 100,000 | 13.026 | 9.153 | 1.42× | 13.391 | 13.271 | 10/10 |
| File primary key ranges | 100,000 | 3.368 | 3.039 | 1.11× | 4.195 | 4.313 | 10/10 |
| File aggregate | 100,000 | 68.944 | 6.916 | 9.97× | 35.953 | 35.184 | 10/10 |
| File numeric filter | 100,000 | 70.724 | 10.370 | 6.82× | 33.453 | 32.261 | 10/10 |
| File text filter | 100,000 | 113.210 | 13.044 | 8.68× | 48.636 | 47.660 | 10/10 |
| File group by | 100,000 | 60.118 | 10.144 | 5.93× | 94.508 | 93.606 | 10/10 |
| File inner join | 100,000 | 3.489 | 2.908 | 1.20× | 3.972 | 3.957 | 10/10 |
| File sort with limit | 100,000 | 32.447 | 7.898 | 4.11× | 23.560 | 23.263 | 10/10 |
| File top 3 per team | 100,000 | 102.746 | 7.552 | 13.60× | 51.859 | 50.762 | 10/10 |
| File filtered aggregate | 100,000 | 35.001 | 7.500 | 4.67× | 30.547 | 29.948 | 10/10 |
| File date bucketing | 100,000 | 40.506 | 6.832 | 5.93× | 20.126 | 19.463 | 10/10 |
| File json extraction | 100,000 | 58.289 | 9.019 | 6.46× | 29.090 | 28.491 | 10/10 |
| File reopen and key hit | 100,000 | 2.863 | 2.596 | 1.10× | 3.297 | 3.414 | 10/10 |

## In-memory SQL time

Blood's median fell in 72 of 72 cases.

| Workload | Rows | Earlier Blood | Current Blood | Change | Earlier SQLite | Current SQLite | Blood ahead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.321 | 0.309 | 1.04× | 0.415 | 0.434 | 10/10 |
| Secondary index | 1,000 | 0.060 | 0.056 | 1.06× | 0.080 | 0.086 | 10/10 |
| Primary key ranges | 1,000 | 0.217 | 0.113 | 1.92× | 0.173 | 0.178 | 10/10 |
| Aggregate | 1,000 | 0.304 | 0.038 | 8.04× | 0.245 | 0.253 | 10/10 |
| Numeric filter | 1,000 | 0.444 | 0.063 | 7.08× | 0.267 | 0.268 | 10/10 |
| Text filter | 1,000 | 0.755 | 0.084 | 8.97× | 0.384 | 0.384 | 10/10 |
| Group by | 1,000 | 0.371 | 0.115 | 3.22× | 0.596 | 0.594 | 10/10 |
| Inner join | 1,000 | 0.314 | 0.134 | 2.35× | 0.241 | 0.242 | 10/10 |
| Sort with limit | 1,000 | 0.287 | 0.090 | 3.19× | 0.371 | 0.364 | 10/10 |
| Top 3 per team | 1,000 | 0.384 | 0.058 | 6.63× | 0.371 | 0.365 | 10/10 |
| Filtered aggregate | 1,000 | 0.128 | 0.049 | 2.63× | 0.188 | 0.190 | 10/10 |
| Date bucketing | 1,000 | 0.180 | 0.028 | 6.50× | 0.135 | 0.136 | 10/10 |
| JSON extraction | 1,000 | 0.337 | 0.034 | 9.83× | 0.216 | 0.217 | 10/10 |
| Bulk append | 1,000 | 0.140 | 0.053 | 2.65× | 0.131 | 0.135 | 10/10 |
| Small commits | 1,000 | 0.031 | 0.027 | 1.12× | 0.033 | 0.030 | 8/10 |
| Indexed update commit | 1,000 | 0.042 | 0.032 | 1.31× | 0.069 | 0.068 | 10/10 |
| Range delete commit | 1,000 | 0.029 | 0.022 | 1.33× | 0.036 | 0.038 | 10/10 |
| Update and delete rollback | 1,000 | 0.049 | 0.030 | 1.61× | 0.036 | 0.035 | 7/10 |
| Key hits and misses | 5,000 | 0.345 | 0.284 | 1.22× | 0.434 | 0.423 | 10/10 |
| Secondary index | 5,000 | 0.172 | 0.082 | 2.10× | 0.241 | 0.245 | 10/10 |
| Primary key ranges | 5,000 | 0.233 | 0.111 | 2.10× | 0.180 | 0.185 | 10/10 |
| Aggregate | 5,000 | 1.586 | 0.091 | 17.40× | 1.270 | 1.250 | 10/10 |
| Numeric filter | 5,000 | 2.311 | 0.176 | 13.15× | 1.329 | 1.308 | 10/10 |
| Text filter | 5,000 | 3.818 | 0.296 | 12.91× | 1.917 | 1.900 | 10/10 |
| Group by | 5,000 | 1.641 | 0.307 | 5.34× | 3.166 | 3.127 | 10/10 |
| Inner join | 5,000 | 0.332 | 0.132 | 2.51× | 0.251 | 0.251 | 10/10 |
| Sort with limit | 5,000 | 0.731 | 0.164 | 4.46× | 1.143 | 1.127 | 10/10 |
| Top 3 per team | 5,000 | 2.065 | 0.114 | 18.19× | 1.861 | 1.846 | 10/10 |
| Filtered aggregate | 5,000 | 0.527 | 0.098 | 5.36× | 0.918 | 0.922 | 10/10 |
| Date bucketing | 5,000 | 0.890 | 0.063 | 14.22× | 0.638 | 0.636 | 10/10 |
| JSON extraction | 5,000 | 1.721 | 0.104 | 16.47× | 1.068 | 1.050 | 10/10 |
| Bulk append | 5,000 | 0.189 | 0.044 | 4.28× | 0.171 | 0.168 | 10/10 |
| Small commits | 5,000 | 0.068 | 0.031 | 2.19× | 0.045 | 0.046 | 10/10 |
| Indexed update commit | 5,000 | 0.088 | 0.057 | 1.53× | 0.141 | 0.143 | 10/10 |
| Range delete commit | 5,000 | 0.065 | 0.035 | 1.83× | 0.066 | 0.076 | 10/10 |
| Update and delete rollback | 5,000 | 0.083 | 0.031 | 2.70× | 0.040 | 0.042 | 10/10 |
| Key hits and misses | 20,000 | 0.373 | 0.295 | 1.26× | 0.467 | 0.462 | 10/10 |
| Secondary index | 20,000 | 0.754 | 0.240 | 3.14× | 0.972 | 0.975 | 10/10 |
| Primary key ranges | 20,000 | 0.244 | 0.118 | 2.07× | 0.202 | 0.199 | 10/10 |
| Aggregate | 20,000 | 6.338 | 0.336 | 18.86× | 5.064 | 5.112 | 10/10 |
| Numeric filter | 20,000 | 9.200 | 0.652 | 14.11× | 5.248 | 5.236 | 10/10 |
| Text filter | 20,000 | 15.335 | 1.179 | 13.01× | 7.735 | 7.628 | 10/10 |
| Group by | 20,000 | 6.818 | 1.125 | 6.06× | 14.755 | 14.521 | 10/10 |
| Inner join | 20,000 | 0.357 | 0.135 | 2.64× | 0.272 | 0.267 | 10/10 |
| Sort with limit | 20,000 | 2.181 | 0.383 | 5.70× | 3.866 | 3.760 | 10/10 |
| Top 3 per team | 20,000 | 9.236 | 0.361 | 25.57× | 7.718 | 7.684 | 10/10 |
| Filtered aggregate | 20,000 | 2.195 | 0.345 | 6.37× | 4.205 | 4.248 | 10/10 |
| Date bucketing | 20,000 | 3.614 | 0.218 | 16.60× | 2.652 | 2.613 | 10/10 |
| JSON extraction | 20,000 | 6.973 | 0.396 | 17.60× | 4.416 | 4.305 | 10/10 |
| Bulk append | 20,000 | 0.312 | 0.050 | 6.24× | 0.263 | 0.259 | 10/10 |
| Small commits | 20,000 | 0.209 | 0.034 | 6.23× | 0.066 | 0.057 | 10/10 |
| Indexed update commit | 20,000 | 0.152 | 0.065 | 2.36× | 0.167 | 0.165 | 10/10 |
| Range delete commit | 20,000 | 0.189 | 0.048 | 3.92× | 0.110 | 0.096 | 10/10 |
| Update and delete rollback | 20,000 | 0.254 | 0.035 | 7.33× | 0.050 | 0.051 | 10/10 |
| Key hits and misses | 100,000 | 0.480 | 0.355 | 1.35× | 0.491 | 0.487 | 10/10 |
| Secondary index | 100,000 | 8.392 | 2.154 | 3.90× | 5.199 | 5.165 | 10/10 |
| Primary key ranges | 100,000 | 0.292 | 0.143 | 2.04× | 0.211 | 0.208 | 10/10 |
| Aggregate | 100,000 | 40.968 | 4.246 | 9.65× | 25.734 | 25.726 | 10/10 |
| Numeric filter | 100,000 | 46.590 | 7.169 | 6.50× | 26.841 | 27.343 | 10/10 |
| Text filter | 100,000 | 92.497 | 11.100 | 8.33× | 38.725 | 38.604 | 10/10 |
| Group by | 100,000 | 36.693 | 10.169 | 3.61× | 85.832 | 84.788 | 10/10 |
| Inner join | 100,000 | 0.372 | 0.154 | 2.42× | 0.271 | 0.269 | 10/10 |
| Sort with limit | 100,000 | 10.493 | 2.891 | 3.63× | 18.105 | 17.939 | 10/10 |
| Top 3 per team | 100,000 | 80.491 | 3.131 | 25.71× | 42.566 | 42.614 | 10/10 |
| Filtered aggregate | 100,000 | 11.603 | 3.572 | 3.25× | 24.331 | 23.933 | 10/10 |
| Date bucketing | 100,000 | 18.699 | 1.966 | 9.51× | 13.784 | 13.659 | 10/10 |
| JSON extraction | 100,000 | 34.963 | 2.476 | 14.12× | 21.748 | 21.628 | 10/10 |
| Bulk append | 100,000 | 1.121 | 0.344 | 3.26× | 0.632 | 0.632 | 10/10 |
| Small commits | 100,000 | 0.855 | 0.048 | 17.76× | 0.067 | 0.056 | 10/10 |
| Indexed update commit | 100,000 | 0.532 | 0.108 | 4.94× | 0.222 | 0.217 | 10/10 |
| Range delete commit | 100,000 | 0.873 | 0.135 | 6.49× | 0.145 | 0.149 | 9/10 |
| Update and delete rollback | 100,000 | 1.385 | 0.053 | 26.30× | 0.059 | 0.068 | 8/10 |
