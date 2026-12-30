# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `d6acbda205e1` with a clean working tree.

## CLI wall time

SQLite CLI 3.55.0 (`34fc8403d2db`) and Blood SQLite (`4eb6c418d800`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.222 ± 0.039 | 2.080 ± 0.034 | 1.07× |
| Memory bulk insert | 1,000 | 2.806 ± 0.048 | 2.257 ± 0.053 | 1.24× |
| File bulk create | 1,000 | 3.406 ± 0.168 | 10.607 ± 0.463 | 0.32× |
| File bulk append | 1,000 | 3.343 ± 0.169 | 10.536 ± 0.536 | 0.32× |
| File small commits | 1,000 | 4.312 ± 0.175 | 34.063 ± 0.819 | 0.13× |
| File indexed update commit | 1,000 | 3.287 ± 0.222 | 10.205 ± 0.392 | 0.32× |
| File range delete commit | 1,000 | 2.852 ± 0.082 | 10.115 ± 0.631 | 0.28× |
| File update and delete rollback | 1,000 | 3.005 ± 0.212 | 2.949 ± 0.325 | 1.02× |
| File key hits and misses | 1,000 | 4.840 ± 0.225 | 3.010 ± 0.077 | 1.61× |
| File secondary index | 1,000 | 2.928 ± 0.190 | 2.546 ± 0.172 | 1.15× |
| File primary key ranges | 1,000 | 3.149 ± 0.136 | 2.714 ± 0.142 | 1.16× |
| File aggregate | 1,000 | 3.468 ± 0.407 | 3.134 ± 0.427 | 1.11× |
| File numeric filter | 1,000 | 2.872 ± 0.058 | 2.546 ± 0.123 | 1.13× |
| File text filter | 1,000 | 3.037 ± 0.102 | 2.524 ± 0.058 | 1.20× |
| File group by | 1,000 | 3.241 ± 0.099 | 2.522 ± 0.118 | 1.29× |
| File inner join | 1,000 | 3.350 ± 0.168 | 2.604 ± 0.158 | 1.29× |
| File sort with limit | 1,000 | 3.599 ± 0.133 | 2.904 ± 0.098 | 1.24× |
| File top 3 per team | 1,000 | 3.716 ± 0.559 | 2.995 ± 0.534 | 1.24× |
| File filtered aggregate | 1,000 | 2.921 ± 0.192 | 2.610 ± 0.101 | 1.12× |
| File date bucketing | 1,000 | 2.746 ± 0.056 | 2.459 ± 0.118 | 1.12× |
| File json extraction | 1,000 | 3.000 ± 0.137 | 2.749 ± 0.263 | 1.09× |
| File reopen and key hit | 1,000 | 2.572 ± 0.069 | 2.393 ± 0.083 | 1.07× |
| Memory bulk insert | 5,000 | 4.958 ± 0.182 | 3.948 ± 0.340 | 1.26× |
| File bulk create | 5,000 | 5.694 ± 0.321 | 11.510 ± 0.524 | 0.49× |
| File bulk append | 5,000 | 3.521 ± 0.162 | 11.006 ± 0.577 | 0.32× |
| File small commits | 5,000 | 4.422 ± 0.149 | 33.381 ± 1.536 | 0.13× |
| File indexed update commit | 5,000 | 3.411 ± 0.117 | 10.743 ± 0.637 | 0.32× |
| File range delete commit | 5,000 | 3.162 ± 0.174 | 10.825 ± 0.324 | 0.29× |
| File update and delete rollback | 5,000 | 2.880 ± 0.123 | 2.654 ± 0.100 | 1.09× |
| File key hits and misses | 5,000 | 5.810 ± 0.210 | 4.363 ± 0.111 | 1.33× |
| File secondary index | 5,000 | 4.310 ± 0.143 | 3.817 ± 0.261 | 1.13× |
| File primary key ranges | 5,000 | 4.185 ± 0.204 | 3.883 ± 0.170 | 1.08× |
| File aggregate | 5,000 | 5.012 ± 0.354 | 3.477 ± 0.210 | 1.44× |
| File numeric filter | 5,000 | 4.205 ± 0.227 | 3.252 ± 0.186 | 1.29× |
| File text filter | 5,000 | 4.865 ± 0.445 | 2.988 ± 0.050 | 1.63× |
| File group by | 5,000 | 5.920 ± 0.205 | 3.051 ± 0.055 | 1.94× |
| File inner join | 5,000 | 3.249 ± 0.094 | 2.888 ± 0.215 | 1.13× |
| File sort with limit | 5,000 | 4.045 ± 0.351 | 2.926 ± 0.186 | 1.38× |
| File top 3 per team | 5,000 | 4.280 ± 0.076 | 3.037 ± 0.227 | 1.41× |
| File filtered aggregate | 5,000 | 3.533 ± 0.144 | 2.818 ± 0.217 | 1.25× |
| File date bucketing | 5,000 | 3.899 ± 0.263 | 2.789 ± 0.024 | 1.40× |
| File json extraction | 5,000 | 3.764 ± 0.073 | 3.528 ± 0.264 | 1.07× |
| File reopen and key hit | 5,000 | 2.527 ± 0.036 | 2.307 ± 0.063 | 1.10× |
| Memory bulk insert | 20,000 | 13.049 ± 0.205 | 8.690 ± 0.407 | 1.50× |
| File bulk create | 20,000 | 13.664 ± 0.713 | 18.438 ± 0.827 | 0.74× |
| File bulk append | 20,000 | 4.521 ± 0.519 | 12.055 ± 0.451 | 0.38× |
| File small commits | 20,000 | 4.833 ± 0.270 | 34.129 ± 0.891 | 0.14× |
| File indexed update commit | 20,000 | 4.920 ± 0.321 | 12.621 ± 0.942 | 0.39× |
| File range delete commit | 20,000 | 4.131 ± 0.150 | 12.304 ± 0.669 | 0.34× |
| File update and delete rollback | 20,000 | 3.951 ± 0.380 | 3.758 ± 0.291 | 1.05× |
| File key hits and misses | 20,000 | 4.418 ± 0.054 | 2.938 ± 0.057 | 1.50× |
| File secondary index | 20,000 | 4.674 ± 0.143 | 4.067 ± 0.280 | 1.15× |
| File primary key ranges | 20,000 | 3.136 ± 0.087 | 2.816 ± 0.101 | 1.11× |
| File aggregate | 20,000 | 7.440 ± 0.148 | 3.230 ± 0.150 | 2.30× |
| File numeric filter | 20,000 | 7.736 ± 0.150 | 3.985 ± 0.099 | 1.94× |
| File text filter | 20,000 | 10.030 ± 0.094 | 4.474 ± 0.084 | 2.24× |
| File group by | 20,000 | 16.521 ± 0.085 | 3.841 ± 0.100 | 4.30× |
| File inner join | 20,000 | 3.209 ± 0.053 | 2.617 ± 0.041 | 1.23× |
| File sort with limit | 20,000 | 6.244 ± 0.119 | 3.437 ± 0.080 | 1.82× |
| File top 3 per team | 20,000 | 10.343 ± 0.277 | 3.460 ± 0.165 | 2.99× |
| File filtered aggregate | 20,000 | 6.664 ± 0.126 | 3.340 ± 0.124 | 2.00× |
| File date bucketing | 20,000 | 5.436 ± 0.165 | 3.405 ± 0.231 | 1.60× |
| File json extraction | 20,000 | 7.119 ± 0.243 | 4.061 ± 0.100 | 1.75× |
| File reopen and key hit | 20,000 | 2.598 ± 0.101 | 2.366 ± 0.058 | 1.10× |
| Memory bulk insert | 100,000 | 59.930 ± 1.289 | 34.322 ± 1.056 | 1.75× |
| File bulk create | 100,000 | 58.672 ± 0.414 | 45.378 ± 0.706 | 1.29× |
| File bulk append | 100,000 | 7.136 ± 0.166 | 17.398 ± 0.568 | 0.41× |
| File small commits | 100,000 | 5.082 ± 0.203 | 46.372 ± 0.829 | 0.11× |
| File indexed update commit | 100,000 | 4.972 ± 0.239 | 16.690 ± 0.878 | 0.30× |
| File range delete commit | 100,000 | 4.844 ± 0.174 | 16.927 ± 0.702 | 0.29× |
| File update and delete rollback | 100,000 | 4.185 ± 0.214 | 7.308 ± 0.304 | 0.57× |
| File key hits and misses | 100,000 | 4.742 ± 0.102 | 3.189 ± 0.071 | 1.49× |
| File secondary index | 100,000 | 17.007 ± 0.247 | 9.061 ± 0.093 | 1.88× |
| File primary key ranges | 100,000 | 3.604 ± 0.348 | 3.222 ± 0.126 | 1.12× |
| File aggregate | 100,000 | 28.644 ± 0.476 | 6.868 ± 0.092 | 4.17× |
| File numeric filter | 100,000 | 32.461 ± 0.380 | 11.209 ± 0.211 | 2.90× |
| File text filter | 100,000 | 43.977 ± 0.329 | 13.617 ± 0.275 | 3.23× |
| File group by | 100,000 | 101.296 ± 0.666 | 10.306 ± 0.266 | 9.83× |
| File inner join | 100,000 | 4.041 ± 0.227 | 3.422 ± 0.426 | 1.18× |
| File sort with limit | 100,000 | 22.686 ± 0.271 | 8.920 ± 0.351 | 2.54× |
| File top 3 per team | 100,000 | 46.560 ± 0.173 | 8.096 ± 0.236 | 5.75× |
| File filtered aggregate | 100,000 | 31.249 ± 0.309 | 8.308 ± 0.173 | 3.76× |
| File date bucketing | 100,000 | 21.010 ± 0.288 | 7.954 ± 0.092 | 2.64× |
| File json extraction | 100,000 | 24.348 ± 0.218 | 9.826 ± 0.353 | 2.48× |
| File reopen and key hit | 100,000 | 2.931 ± 0.190 | 2.565 ± 0.049 | 1.14× |

## Steady-state SQL time

SQLite library 3.55.0 (`a5b51c3813d5`) and Blood SQLite (`4eb6c418d800`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.326 ± 0.006 | 0.287 ± 0.008 | 1.13× |
| Secondary index | 1,000 | 0.082 ± 0.001 | 0.054 ± 0.002 | 1.52× |
| Primary key ranges | 1,000 | 0.217 ± 0.002 | 0.115 ± 0.002 | 1.89× |
| Aggregate | 1,000 | 0.230 ± 0.003 | 0.039 ± 0.002 | 5.84× |
| Numeric filter | 1,000 | 0.248 ± 0.003 | 0.060 ± 0.001 | 4.15× |
| Text filter | 1,000 | 0.373 ± 0.005 | 0.086 ± 0.002 | 4.33× |
| Group by | 1,000 | 0.584 ± 0.019 | 0.115 ± 0.002 | 5.06× |
| Inner join | 1,000 | 0.281 ± 0.002 | 0.137 ± 0.008 | 2.05× |
| Sort with limit | 1,000 | 0.332 ± 0.003 | 0.091 ± 0.002 | 3.65× |
| Top 3 per team | 1,000 | 0.390 ± 0.008 | 0.071 ± 0.002 | 5.48× |
| Filtered aggregate | 1,000 | 0.194 ± 0.012 | 0.053 ± 0.005 | 3.69× |
| Date bucketing | 1,000 | 0.130 ± 0.002 | 0.027 ± 0.001 | 4.73× |
| JSON extraction | 1,000 | 0.206 ± 0.007 | 0.035 ± 0.004 | 5.89× |
| Bulk append | 1,000 | 0.141 ± 0.002 | 0.055 ± 0.004 | 2.56× |
| Small commits | 1,000 | 0.037 ± 0.001 | 0.030 ± 0.002 | 1.25× |
| Indexed update commit | 1,000 | 0.071 ± 0.001 | 0.035 ± 0.004 | 2.02× |
| Range delete commit | 1,000 | 0.043 ± 0.002 | 0.026 ± 0.003 | 1.63× |
| Update and delete rollback | 1,000 | 0.042 ± 0.001 | 0.030 ± 0.003 | 1.37× |
| Key hits and misses | 5,000 | 0.355 ± 0.011 | 0.288 ± 0.003 | 1.24× |
| Secondary index | 5,000 | 0.277 ± 0.008 | 0.093 ± 0.010 | 2.98× |
| Primary key ranges | 5,000 | 0.233 ± 0.003 | 0.122 ± 0.005 | 1.90× |
| Aggregate | 5,000 | 1.169 ± 0.026 | 0.099 ± 0.003 | 11.76× |
| Numeric filter | 5,000 | 1.238 ± 0.011 | 0.183 ± 0.007 | 6.77× |
| Text filter | 5,000 | 1.853 ± 0.022 | 0.303 ± 0.006 | 6.11× |
| Group by | 5,000 | 3.010 ± 0.015 | 0.311 ± 0.006 | 9.66× |
| Inner join | 5,000 | 0.296 ± 0.009 | 0.136 ± 0.005 | 2.18× |
| Sort with limit | 5,000 | 1.101 ± 0.037 | 0.186 ± 0.014 | 5.92× |
| Top 3 per team | 5,000 | 1.709 ± 0.040 | 0.123 ± 0.003 | 13.95× |
| Filtered aggregate | 5,000 | 0.873 ± 0.018 | 0.104 ± 0.004 | 8.37× |
| Date bucketing | 5,000 | 0.617 ± 0.017 | 0.068 ± 0.002 | 9.07× |
| JSON extraction | 5,000 | 1.014 ± 0.020 | 0.109 ± 0.003 | 9.32× |
| Bulk append | 5,000 | 0.183 ± 0.009 | 0.049 ± 0.002 | 3.72× |
| Small commits | 5,000 | 0.048 ± 0.002 | 0.032 ± 0.003 | 1.48× |
| Indexed update commit | 5,000 | 0.145 ± 0.007 | 0.055 ± 0.002 | 2.64× |
| Range delete commit | 5,000 | 0.083 ± 0.007 | 0.040 ± 0.003 | 2.08× |
| Update and delete rollback | 5,000 | 0.052 ± 0.002 | 0.038 ± 0.006 | 1.37× |
| Key hits and misses | 20,000 | 0.366 ± 0.015 | 0.313 ± 0.011 | 1.17× |
| Secondary index | 20,000 | 1.046 ± 0.011 | 0.256 ± 0.016 | 4.09× |
| Primary key ranges | 20,000 | 0.247 ± 0.005 | 0.117 ± 0.002 | 2.12× |
| Aggregate | 20,000 | 4.761 ± 0.085 | 0.339 ± 0.015 | 14.05× |
| Numeric filter | 20,000 | 4.922 ± 0.026 | 0.664 ± 0.011 | 7.41× |
| Text filter | 20,000 | 7.375 ± 0.040 | 1.203 ± 0.011 | 6.13× |
| Group by | 20,000 | 14.280 ± 0.234 | 1.220 ± 0.068 | 11.70× |
| Inner join | 20,000 | 0.312 ± 0.005 | 0.137 ± 0.002 | 2.28× |
| Sort with limit | 20,000 | 3.451 ± 0.047 | 0.392 ± 0.016 | 8.80× |
| Top 3 per team | 20,000 | 7.077 ± 0.116 | 0.414 ± 0.028 | 17.11× |
| Filtered aggregate | 20,000 | 3.857 ± 0.010 | 0.348 ± 0.016 | 11.08× |
| Date bucketing | 20,000 | 2.490 ± 0.012 | 0.225 ± 0.007 | 11.07× |
| JSON extraction | 20,000 | 4.034 ± 0.036 | 0.400 ± 0.004 | 10.09× |
| Bulk append | 20,000 | 0.296 ± 0.011 | 0.057 ± 0.002 | 5.17× |
| Small commits | 20,000 | 0.062 ± 0.003 | 0.033 ± 0.004 | 1.85× |
| Indexed update commit | 20,000 | 0.173 ± 0.003 | 0.067 ± 0.003 | 2.60× |
| Range delete commit | 20,000 | 0.113 ± 0.003 | 0.049 ± 0.005 | 2.30× |
| Update and delete rollback | 20,000 | 0.059 ± 0.004 | 0.039 ± 0.003 | 1.52× |
| Key hits and misses | 100,000 | 0.375 ± 0.006 | 0.360 ± 0.014 | 1.04× |
| Secondary index | 100,000 | 5.362 ± 0.074 | 2.685 ± 0.289 | 2.00× |
| Primary key ranges | 100,000 | 0.235 ± 0.006 | 0.146 ± 0.008 | 1.62× |
| Aggregate | 100,000 | 23.577 ± 0.248 | 4.574 ± 0.172 | 5.15× |
| Numeric filter | 100,000 | 24.927 ± 0.170 | 6.312 ± 0.312 | 3.95× |
| Text filter | 100,000 | 37.027 ± 0.165 | 11.459 ± 0.209 | 3.23× |
| Group by | 100,000 | 96.184 ± 0.920 | 11.936 ± 1.154 | 8.06× |
| Inner join | 100,000 | 0.301 ± 0.005 | 0.154 ± 0.004 | 1.96× |
| Sort with limit | 100,000 | 16.254 ± 0.345 | 3.074 ± 0.141 | 5.29× |
| Top 3 per team | 100,000 | 41.966 ± 0.173 | 3.391 ± 0.273 | 12.38× |
| Filtered aggregate | 100,000 | 26.461 ± 0.211 | 3.985 ± 0.296 | 6.64× |
| Date bucketing | 100,000 | 16.674 ± 0.307 | 2.322 ± 0.176 | 7.18× |
| JSON extraction | 100,000 | 20.748 ± 0.291 | 2.702 ± 0.091 | 7.68× |
| Bulk append | 100,000 | 0.658 ± 0.018 | 0.400 ± 0.013 | 1.65× |
| Small commits | 100,000 | 0.063 ± 0.002 | 0.045 ± 0.003 | 1.39× |
| Indexed update commit | 100,000 | 0.212 ± 0.005 | 0.104 ± 0.002 | 2.04× |
| Range delete commit | 100,000 | 0.146 ± 0.004 | 0.133 ± 0.013 | 1.10× |
| Update and delete rollback | 100,000 | 0.069 ± 0.003 | 0.054 ± 0.003 | 1.27× |
