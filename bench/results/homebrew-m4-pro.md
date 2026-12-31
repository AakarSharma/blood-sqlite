# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 20 measured pairs after 4 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fde8ee6fae88` with a clean working tree.

## CLI wall time

SQLite CLI 3.53.4 (`7cb4106f0c7f`) and Blood SQLite (`4cf689bc80df`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.736 ± 0.150 | 2.275 ± 0.084 | 1.20× |
| Memory bulk insert | 1,000 | 3.200 ± 0.038 | 2.409 ± 0.042 | 1.33× |
| File bulk create | 1,000 | 5.263 ± 0.303 | 4.321 ± 0.334 | 1.22× |
| File bulk append | 1,000 | 4.750 ± 0.378 | 4.036 ± 0.311 | 1.18× |
| File small commits | 1,000 | 4.581 ± 0.355 | 3.651 ± 0.159 | 1.25× |
| File indexed update commit | 1,000 | 3.649 ± 0.234 | 3.047 ± 0.152 | 1.20× |
| File range delete commit | 1,000 | 3.242 ± 0.078 | 2.812 ± 0.087 | 1.15× |
| File update and delete rollback | 1,000 | 3.236 ± 0.056 | 2.564 ± 0.102 | 1.26× |
| File key hits and misses | 1,000 | 4.839 ± 0.125 | 2.831 ± 0.061 | 1.71× |
| File secondary index | 1,000 | 3.155 ± 0.097 | 2.511 ± 0.104 | 1.26× |
| File primary key ranges | 1,000 | 3.412 ± 0.058 | 2.500 ± 0.044 | 1.36× |
| File aggregate | 1,000 | 3.230 ± 0.046 | 2.435 ± 0.052 | 1.33× |
| File numeric filter | 1,000 | 3.228 ± 0.086 | 2.553 ± 0.123 | 1.26× |
| File text filter | 1,000 | 3.564 ± 0.077 | 2.635 ± 0.040 | 1.35× |
| File group by | 1,000 | 3.654 ± 0.068 | 2.564 ± 0.043 | 1.43× |
| File inner join | 1,000 | 3.590 ± 0.110 | 2.507 ± 0.094 | 1.43× |
| File sort with limit | 1,000 | 3.489 ± 0.106 | 2.607 ± 0.107 | 1.34× |
| File top 3 per team | 1,000 | 3.429 ± 0.090 | 2.505 ± 0.117 | 1.37× |
| File filtered aggregate | 1,000 | 3.007 ± 0.049 | 2.424 ± 0.086 | 1.24× |
| File date bucketing | 1,000 | 2.980 ± 0.113 | 2.436 ± 0.118 | 1.22× |
| File json extraction | 1,000 | 3.024 ± 0.075 | 2.448 ± 0.048 | 1.24× |
| File reopen and key hit | 1,000 | 2.862 ± 0.079 | 2.398 ± 0.058 | 1.19× |
| Memory bulk insert | 5,000 | 5.593 ± 0.086 | 3.571 ± 0.085 | 1.57× |
| File bulk create | 5,000 | 6.077 ± 0.102 | 4.061 ± 0.107 | 1.50× |
| File bulk append | 5,000 | 3.692 ± 0.097 | 2.965 ± 0.051 | 1.25× |
| File small commits | 5,000 | 4.012 ± 0.161 | 3.416 ± 0.112 | 1.17× |
| File indexed update commit | 5,000 | 3.473 ± 0.098 | 2.902 ± 0.074 | 1.20× |
| File range delete commit | 5,000 | 3.270 ± 0.102 | 2.838 ± 0.103 | 1.15× |
| File update and delete rollback | 5,000 | 3.262 ± 0.128 | 2.524 ± 0.088 | 1.29× |
| File key hits and misses | 5,000 | 5.146 ± 0.106 | 2.950 ± 0.094 | 1.74× |
| File secondary index | 5,000 | 3.617 ± 0.082 | 2.726 ± 0.109 | 1.33× |
| File primary key ranges | 5,000 | 3.449 ± 0.040 | 2.551 ± 0.084 | 1.35× |
| File aggregate | 5,000 | 4.336 ± 0.116 | 2.579 ± 0.055 | 1.68× |
| File numeric filter | 5,000 | 5.107 ± 0.174 | 3.453 ± 0.187 | 1.48× |
| File text filter | 5,000 | 5.112 ± 0.090 | 3.029 ± 0.065 | 1.69× |
| File group by | 5,000 | 6.352 ± 0.085 | 2.896 ± 0.065 | 2.19× |
| File inner join | 5,000 | 3.504 ± 0.053 | 2.538 ± 0.066 | 1.38× |
| File sort with limit | 5,000 | 4.204 ± 0.077 | 2.777 ± 0.092 | 1.51× |
| File top 3 per team | 5,000 | 5.006 ± 0.079 | 2.690 ± 0.091 | 1.86× |
| File filtered aggregate | 5,000 | 4.050 ± 0.117 | 2.770 ± 0.089 | 1.46× |
| File date bucketing | 5,000 | 3.785 ± 0.065 | 2.750 ± 0.061 | 1.38× |
| File json extraction | 5,000 | 4.123 ± 0.098 | 2.740 ± 0.075 | 1.51× |
| File reopen and key hit | 5,000 | 2.998 ± 0.148 | 2.565 ± 0.163 | 1.17× |
| Memory bulk insert | 20,000 | 14.751 ± 0.083 | 7.665 ± 0.104 | 1.92× |
| File bulk create | 20,000 | 15.546 ± 0.417 | 8.599 ± 0.256 | 1.81× |
| File bulk append | 20,000 | 4.429 ± 0.122 | 3.393 ± 0.087 | 1.31× |
| File small commits | 20,000 | 4.499 ± 0.189 | 3.950 ± 0.163 | 1.14× |
| File indexed update commit | 20,000 | 3.825 ± 0.167 | 3.333 ± 0.047 | 1.15× |
| File range delete commit | 20,000 | 3.841 ± 0.189 | 3.338 ± 0.071 | 1.15× |
| File update and delete rollback | 20,000 | 3.481 ± 0.200 | 2.582 ± 0.090 | 1.35× |
| File key hits and misses | 20,000 | 5.193 ± 0.118 | 3.056 ± 0.083 | 1.70× |
| File secondary index | 20,000 | 4.823 ± 0.053 | 3.145 ± 0.057 | 1.53× |
| File primary key ranges | 20,000 | 3.563 ± 0.067 | 2.599 ± 0.067 | 1.37× |
| File aggregate | 20,000 | 8.685 ± 0.114 | 3.112 ± 0.078 | 2.79× |
| File numeric filter | 20,000 | 8.668 ± 0.106 | 3.774 ± 0.100 | 2.30× |
| File text filter | 20,000 | 11.354 ± 0.123 | 4.287 ± 0.047 | 2.65× |
| File group by | 20,000 | 18.174 ± 0.171 | 3.967 ± 0.076 | 4.58× |
| File inner join | 20,000 | 3.702 ± 0.113 | 2.692 ± 0.102 | 1.38× |
| File sort with limit | 20,000 | 7.003 ± 0.065 | 3.202 ± 0.082 | 2.19× |
| File top 3 per team | 20,000 | 11.525 ± 0.107 | 3.154 ± 0.092 | 3.65× |
| File filtered aggregate | 20,000 | 7.540 ± 0.069 | 3.338 ± 0.102 | 2.26× |
| File date bucketing | 20,000 | 5.941 ± 0.068 | 3.096 ± 0.110 | 1.92× |
| File json extraction | 20,000 | 7.772 ± 0.094 | 3.475 ± 0.068 | 2.24× |
| File reopen and key hit | 20,000 | 2.883 ± 0.042 | 2.376 ± 0.080 | 1.21× |
| Memory bulk insert | 100,000 | 68.682 ± 0.677 | 30.060 ± 0.175 | 2.28× |
| File bulk create | 100,000 | 69.944 ± 1.400 | 32.528 ± 0.294 | 2.15× |
| File bulk append | 100,000 | 8.254 ± 0.371 | 6.107 ± 0.126 | 1.35× |
| File small commits | 100,000 | 5.176 ± 0.265 | 5.519 ± 0.198 | 0.94× |
| File indexed update commit | 100,000 | 5.710 ± 0.400 | 5.869 ± 0.159 | 0.97× |
| File range delete commit | 100,000 | 5.391 ± 0.225 | 5.671 ± 0.109 | 0.95× |
| File update and delete rollback | 100,000 | 4.312 ± 0.118 | 3.281 ± 0.111 | 1.31× |
| File key hits and misses | 100,000 | 5.262 ± 0.091 | 3.208 ± 0.088 | 1.64× |
| File secondary index | 100,000 | 19.742 ± 0.500 | 5.774 ± 0.229 | 3.42× |
| File primary key ranges | 100,000 | 3.990 ± 0.093 | 3.013 ± 0.081 | 1.32× |
| File aggregate | 100,000 | 34.009 ± 0.748 | 5.965 ± 0.181 | 5.70× |
| File numeric filter | 100,000 | 34.659 ± 0.374 | 9.054 ± 0.134 | 3.83× |
| File text filter | 100,000 | 48.869 ± 0.877 | 12.257 ± 0.253 | 3.99× |
| File group by | 100,000 | 111.596 ± 1.821 | 10.715 ± 0.162 | 10.41× |
| File inner join | 100,000 | 3.885 ± 0.150 | 2.889 ± 0.120 | 1.34× |
| File sort with limit | 100,000 | 25.542 ± 0.484 | 6.646 ± 0.134 | 3.84× |
| File top 3 per team | 100,000 | 54.250 ± 0.658 | 6.581 ± 0.112 | 8.24× |
| File filtered aggregate | 100,000 | 33.408 ± 0.236 | 7.107 ± 0.203 | 4.70× |
| File date bucketing | 100,000 | 22.867 ± 0.428 | 6.047 ± 0.146 | 3.78× |
| File json extraction | 100,000 | 27.864 ± 0.877 | 8.028 ± 0.239 | 3.47× |
| File reopen and key hit | 100,000 | 3.231 ± 0.091 | 2.764 ± 0.065 | 1.17× |

## Steady-state SQL time

SQLite library 3.53.4 (`2ecda4b1df06`) and Blood SQLite (`4cf689bc80df`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.388 ± 0.007 | 0.280 ± 0.003 | 1.39× |
| Secondary index | 1,000 | 0.086 ± 0.001 | 0.053 ± 0.002 | 1.61× |
| Primary key ranges | 1,000 | 0.237 ± 0.003 | 0.115 ± 0.002 | 2.06× |
| Aggregate | 1,000 | 0.287 ± 0.011 | 0.040 ± 0.002 | 7.24× |
| Numeric filter | 1,000 | 0.280 ± 0.005 | 0.063 ± 0.002 | 4.45× |
| Text filter | 1,000 | 0.431 ± 0.006 | 0.088 ± 0.002 | 4.92× |
| Group by | 1,000 | 0.664 ± 0.012 | 0.123 ± 0.002 | 5.38× |
| Inner join | 1,000 | 0.304 ± 0.004 | 0.138 ± 0.002 | 2.21× |
| Sort with limit | 1,000 | 0.370 ± 0.005 | 0.092 ± 0.002 | 4.03× |
| Top 3 per team | 1,000 | 0.404 ± 0.004 | 0.061 ± 0.003 | 6.59× |
| Filtered aggregate | 1,000 | 0.202 ± 0.002 | 0.049 ± 0.003 | 4.16× |
| Date bucketing | 1,000 | 0.144 ± 0.002 | 0.030 ± 0.003 | 4.82× |
| JSON extraction | 1,000 | 0.233 ± 0.004 | 0.037 ± 0.002 | 6.35× |
| Bulk append | 1,000 | 0.152 ± 0.002 | 0.051 ± 0.003 | 2.99× |
| Small commits | 1,000 | 0.039 ± 0.001 | 0.032 ± 0.003 | 1.20× |
| Indexed update commit | 1,000 | 0.073 ± 0.001 | 0.036 ± 0.003 | 2.03× |
| Range delete commit | 1,000 | 0.040 ± 0.001 | 0.025 ± 0.003 | 1.60× |
| Update and delete rollback | 1,000 | 0.038 ± 0.001 | 0.031 ± 0.003 | 1.21× |
| Key hits and misses | 5,000 | 0.416 ± 0.005 | 0.276 ± 0.002 | 1.51× |
| Secondary index | 5,000 | 0.287 ± 0.010 | 0.082 ± 0.003 | 3.52× |
| Primary key ranges | 5,000 | 0.258 ± 0.007 | 0.112 ± 0.003 | 2.30× |
| Aggregate | 5,000 | 1.417 ± 0.027 | 0.094 ± 0.003 | 15.01× |
| Numeric filter | 5,000 | 1.370 ± 0.013 | 0.181 ± 0.007 | 7.58× |
| Text filter | 5,000 | 2.158 ± 0.011 | 0.305 ± 0.005 | 7.08× |
| Group by | 5,000 | 3.334 ± 0.022 | 0.327 ± 0.006 | 10.20× |
| Inner join | 5,000 | 0.328 ± 0.005 | 0.133 ± 0.003 | 2.47× |
| Sort with limit | 5,000 | 1.195 ± 0.023 | 0.159 ± 0.003 | 7.51× |
| Top 3 per team | 5,000 | 2.080 ± 0.015 | 0.119 ± 0.003 | 17.47× |
| Filtered aggregate | 5,000 | 0.997 ± 0.008 | 0.102 ± 0.003 | 9.80× |
| Date bucketing | 5,000 | 0.715 ± 0.013 | 0.067 ± 0.003 | 10.66× |
| JSON extraction | 5,000 | 1.185 ± 0.013 | 0.110 ± 0.003 | 10.81× |
| Bulk append | 5,000 | 0.195 ± 0.005 | 0.044 ± 0.003 | 4.40× |
| Small commits | 5,000 | 0.052 ± 0.001 | 0.031 ± 0.004 | 1.67× |
| Indexed update commit | 5,000 | 0.151 ± 0.006 | 0.050 ± 0.002 | 3.03× |
| Range delete commit | 5,000 | 0.080 ± 0.002 | 0.030 ± 0.004 | 2.63× |
| Update and delete rollback | 5,000 | 0.046 ± 0.002 | 0.035 ± 0.003 | 1.32× |
| Key hits and misses | 20,000 | 0.434 ± 0.003 | 0.291 ± 0.006 | 1.49× |
| Secondary index | 20,000 | 1.109 ± 0.009 | 0.244 ± 0.007 | 4.54× |
| Primary key ranges | 20,000 | 0.267 ± 0.006 | 0.119 ± 0.002 | 2.24× |
| Aggregate | 20,000 | 5.627 ± 0.129 | 0.335 ± 0.012 | 16.78× |
| Numeric filter | 20,000 | 5.463 ± 0.021 | 0.652 ± 0.008 | 8.37× |
| Text filter | 20,000 | 8.604 ± 0.077 | 1.195 ± 0.008 | 7.20× |
| Group by | 20,000 | 15.327 ± 0.127 | 1.176 ± 0.013 | 13.04× |
| Inner join | 20,000 | 0.333 ± 0.004 | 0.141 ± 0.003 | 2.37× |
| Sort with limit | 20,000 | 4.003 ± 0.090 | 0.375 ± 0.004 | 10.68× |
| Top 3 per team | 20,000 | 8.611 ± 0.050 | 0.365 ± 0.010 | 23.57× |
| Filtered aggregate | 20,000 | 4.460 ± 0.026 | 0.351 ± 0.009 | 12.70× |
| Date bucketing | 20,000 | 2.908 ± 0.026 | 0.224 ± 0.008 | 12.96× |
| JSON extraction | 20,000 | 4.803 ± 0.092 | 0.409 ± 0.013 | 11.73× |
| Bulk append | 20,000 | 0.292 ± 0.005 | 0.050 ± 0.003 | 5.85× |
| Small commits | 20,000 | 0.063 ± 0.002 | 0.036 ± 0.003 | 1.76× |
| Indexed update commit | 20,000 | 0.182 ± 0.005 | 0.064 ± 0.005 | 2.87× |
| Range delete commit | 20,000 | 0.107 ± 0.004 | 0.046 ± 0.002 | 2.30× |
| Update and delete rollback | 20,000 | 0.055 ± 0.002 | 0.042 ± 0.005 | 1.32× |
| Key hits and misses | 100,000 | 0.455 ± 0.006 | 0.335 ± 0.005 | 1.36× |
| Secondary index | 100,000 | 5.885 ± 0.052 | 2.609 ± 0.104 | 2.26× |
| Primary key ranges | 100,000 | 0.272 ± 0.009 | 0.157 ± 0.004 | 1.73× |
| Aggregate | 100,000 | 28.241 ± 0.755 | 5.055 ± 0.241 | 5.59× |
| Numeric filter | 100,000 | 27.939 ± 0.262 | 7.286 ± 0.307 | 3.83× |
| Text filter | 100,000 | 43.782 ± 0.526 | 14.103 ± 0.912 | 3.10× |
| Group by | 100,000 | 103.894 ± 1.577 | 14.183 ± 0.618 | 7.33× |
| Inner join | 100,000 | 0.326 ± 0.009 | 0.162 ± 0.004 | 2.01× |
| Sort with limit | 100,000 | 19.487 ± 0.491 | 3.569 ± 0.404 | 5.46× |
| Top 3 per team | 100,000 | 51.677 ± 0.700 | 3.554 ± 0.108 | 14.54× |
| Filtered aggregate | 100,000 | 30.047 ± 1.097 | 4.585 ± 0.290 | 6.55× |
| Date bucketing | 100,000 | 19.189 ± 0.840 | 2.386 ± 0.072 | 8.04× |
| JSON extraction | 100,000 | 23.873 ± 0.263 | 2.623 ± 0.065 | 9.10× |
| Bulk append | 100,000 | 0.690 ± 0.006 | 0.326 ± 0.010 | 2.11× |
| Small commits | 100,000 | 0.061 ± 0.002 | 0.048 ± 0.002 | 1.28× |
| Indexed update commit | 100,000 | 0.222 ± 0.005 | 0.093 ± 0.003 | 2.38× |
| Range delete commit | 100,000 | 0.153 ± 0.007 | 0.125 ± 0.003 | 1.22× |
| Update and delete rollback | 100,000 | 0.064 ± 0.003 | 0.051 ± 0.001 | 1.24× |
