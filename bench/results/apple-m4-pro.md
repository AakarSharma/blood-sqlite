# Blood SQLite vs SQLite benchmarks

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 20 measured pairs after 4 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `fde8ee6fae88` with a clean working tree.

## CLI wall time

SQLite CLI 3.51.0 (`96f2e9df7e30`) and Blood SQLite (`4cf689bc80df`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.766 ± 0.114 | 2.241 ± 0.062 | 1.23× |
| Memory bulk insert | 1,000 | 3.757 ± 0.211 | 2.590 ± 0.066 | 1.45× |
| File bulk create | 1,000 | 3.995 ± 0.162 | 2.986 ± 0.073 | 1.34× |
| File bulk append | 1,000 | 3.825 ± 0.230 | 2.895 ± 0.084 | 1.32× |
| File small commits | 1,000 | 4.475 ± 0.264 | 3.572 ± 0.129 | 1.25× |
| File indexed update commit | 1,000 | 3.450 ± 0.257 | 2.762 ± 0.096 | 1.25× |
| File range delete commit | 1,000 | 3.705 ± 0.267 | 2.946 ± 0.188 | 1.26× |
| File update and delete rollback | 1,000 | 3.317 ± 0.128 | 2.597 ± 0.108 | 1.28× |
| File key hits and misses | 1,000 | 5.730 ± 0.483 | 2.948 ± 0.112 | 1.94× |
| File secondary index | 1,000 | 4.084 ± 0.280 | 2.967 ± 0.178 | 1.38× |
| File primary key ranges | 1,000 | 4.070 ± 0.297 | 2.721 ± 0.140 | 1.50× |
| File aggregate | 1,000 | 3.423 ± 0.089 | 2.548 ± 0.062 | 1.34× |
| File numeric filter | 1,000 | 3.376 ± 0.233 | 2.520 ± 0.041 | 1.34× |
| File text filter | 1,000 | 3.551 ± 0.157 | 2.540 ± 0.098 | 1.40× |
| File group by | 1,000 | 3.744 ± 0.169 | 2.544 ± 0.080 | 1.47× |
| File inner join | 1,000 | 3.565 ± 0.079 | 2.454 ± 0.047 | 1.45× |
| File sort with limit | 1,000 | 3.936 ± 0.356 | 2.829 ± 0.259 | 1.39× |
| File top 3 per team | 1,000 | 3.568 ± 0.139 | 2.578 ± 0.138 | 1.38× |
| File filtered aggregate | 1,000 | 3.327 ± 0.131 | 2.600 ± 0.063 | 1.28× |
| File date bucketing | 1,000 | 3.281 ± 0.241 | 2.541 ± 0.072 | 1.29× |
| File json extraction | 1,000 | 3.363 ± 0.114 | 2.533 ± 0.066 | 1.33× |
| File reopen and key hit | 1,000 | 2.979 ± 0.195 | 2.401 ± 0.091 | 1.24× |
| Memory bulk insert | 5,000 | 5.867 ± 0.173 | 3.643 ± 0.068 | 1.61× |
| File bulk create | 5,000 | 6.238 ± 0.224 | 4.072 ± 0.105 | 1.53× |
| File bulk append | 5,000 | 3.686 ± 0.199 | 2.933 ± 0.096 | 1.26× |
| File small commits | 5,000 | 4.357 ± 0.182 | 3.503 ± 0.127 | 1.24× |
| File indexed update commit | 5,000 | 3.700 ± 0.145 | 2.989 ± 0.093 | 1.24× |
| File range delete commit | 5,000 | 3.608 ± 0.089 | 2.980 ± 0.095 | 1.21× |
| File update and delete rollback | 5,000 | 3.621 ± 0.271 | 2.648 ± 0.161 | 1.37× |
| File key hits and misses | 5,000 | 5.397 ± 0.138 | 2.945 ± 0.100 | 1.83× |
| File secondary index | 5,000 | 4.409 ± 0.282 | 3.210 ± 0.188 | 1.37× |
| File primary key ranges | 5,000 | 3.821 ± 0.195 | 2.691 ± 0.086 | 1.42× |
| File aggregate | 5,000 | 4.800 ± 0.233 | 2.690 ± 0.081 | 1.78× |
| File numeric filter | 5,000 | 4.725 ± 0.276 | 2.890 ± 0.142 | 1.64× |
| File text filter | 5,000 | 5.430 ± 0.147 | 3.042 ± 0.129 | 1.79× |
| File group by | 5,000 | 6.794 ± 0.281 | 3.125 ± 0.287 | 2.17× |
| File inner join | 5,000 | 3.845 ± 0.094 | 2.635 ± 0.040 | 1.46× |
| File sort with limit | 5,000 | 4.606 ± 0.096 | 2.788 ± 0.078 | 1.65× |
| File top 3 per team | 5,000 | 5.198 ± 0.145 | 2.767 ± 0.113 | 1.88× |
| File filtered aggregate | 5,000 | 4.164 ± 0.147 | 2.695 ± 0.101 | 1.55× |
| File date bucketing | 5,000 | 3.839 ± 0.143 | 2.610 ± 0.098 | 1.47× |
| File json extraction | 5,000 | 4.316 ± 0.265 | 2.726 ± 0.095 | 1.58× |
| File reopen and key hit | 5,000 | 3.125 ± 0.207 | 2.448 ± 0.092 | 1.28× |
| Memory bulk insert | 20,000 | 15.160 ± 0.154 | 7.876 ± 0.133 | 1.92× |
| File bulk create | 20,000 | 16.117 ± 0.655 | 8.754 ± 0.172 | 1.84× |
| File bulk append | 20,000 | 6.616 ± 0.440 | 3.691 ± 0.132 | 1.79× |
| File small commits | 20,000 | 5.233 ± 0.368 | 4.282 ± 0.200 | 1.22× |
| File indexed update commit | 20,000 | 4.442 ± 0.199 | 3.655 ± 0.081 | 1.22× |
| File range delete commit | 20,000 | 4.415 ± 0.137 | 3.632 ± 0.139 | 1.22× |
| File update and delete rollback | 20,000 | 3.855 ± 0.198 | 2.762 ± 0.137 | 1.40× |
| File key hits and misses | 20,000 | 5.813 ± 0.077 | 3.042 ± 0.093 | 1.91× |
| File secondary index | 20,000 | 5.338 ± 0.163 | 3.163 ± 0.046 | 1.69× |
| File primary key ranges | 20,000 | 3.918 ± 0.180 | 2.702 ± 0.115 | 1.45× |
| File aggregate | 20,000 | 9.622 ± 0.245 | 3.202 ± 0.066 | 3.01× |
| File numeric filter | 20,000 | 9.103 ± 0.193 | 3.839 ± 0.115 | 2.37× |
| File text filter | 20,000 | 11.971 ± 0.182 | 4.364 ± 0.109 | 2.74× |
| File group by | 20,000 | 19.063 ± 0.235 | 4.179 ± 0.157 | 4.56× |
| File inner join | 20,000 | 4.012 ± 0.104 | 2.684 ± 0.071 | 1.49× |
| File sort with limit | 20,000 | 7.700 ± 0.181 | 3.402 ± 0.098 | 2.26× |
| File top 3 per team | 20,000 | 11.908 ± 0.072 | 3.405 ± 0.098 | 3.50× |
| File filtered aggregate | 20,000 | 7.845 ± 0.078 | 3.331 ± 0.061 | 2.36× |
| File date bucketing | 20,000 | 6.402 ± 0.088 | 3.236 ± 0.089 | 1.98× |
| File json extraction | 20,000 | 8.215 ± 0.102 | 3.547 ± 0.063 | 2.32× |
| File reopen and key hit | 20,000 | 3.194 ± 0.118 | 2.582 ± 0.106 | 1.24× |
| Memory bulk insert | 100,000 | 66.572 ± 0.429 | 30.278 ± 0.192 | 2.20× |
| File bulk create | 100,000 | 68.484 ± 1.084 | 32.780 ± 0.217 | 2.09× |
| File bulk append | 100,000 | 10.155 ± 0.797 | 7.189 ± 0.173 | 1.41× |
| File small commits | 100,000 | 5.887 ± 0.238 | 5.704 ± 0.175 | 1.03× |
| File indexed update commit | 100,000 | 6.122 ± 0.226 | 5.878 ± 0.156 | 1.04× |
| File range delete commit | 100,000 | 5.968 ± 0.168 | 5.817 ± 0.099 | 1.03× |
| File update and delete rollback | 100,000 | 4.790 ± 0.147 | 3.597 ± 0.057 | 1.33× |
| File key hits and misses | 100,000 | 6.264 ± 0.095 | 3.468 ± 0.091 | 1.81× |
| File secondary index | 100,000 | 13.978 ± 0.320 | 5.735 ± 0.117 | 2.44× |
| File primary key ranges | 100,000 | 4.458 ± 0.116 | 3.102 ± 0.089 | 1.44× |
| File aggregate | 100,000 | 35.208 ± 0.645 | 6.090 ± 0.187 | 5.78× |
| File numeric filter | 100,000 | 32.954 ± 0.436 | 9.024 ± 0.177 | 3.65× |
| File text filter | 100,000 | 49.689 ± 0.966 | 12.497 ± 0.129 | 3.98× |
| File group by | 100,000 | 94.229 ± 0.634 | 10.766 ± 0.372 | 8.75× |
| File inner join | 100,000 | 4.451 ± 0.145 | 3.084 ± 0.116 | 1.44× |
| File sort with limit | 100,000 | 24.167 ± 0.478 | 6.879 ± 0.176 | 3.51× |
| File top 3 per team | 100,000 | 52.273 ± 0.610 | 6.733 ± 0.258 | 7.76× |
| File filtered aggregate | 100,000 | 30.417 ± 0.311 | 7.120 ± 0.241 | 4.27× |
| File date bucketing | 100,000 | 20.087 ± 0.196 | 6.237 ± 0.189 | 3.22× |
| File json extraction | 100,000 | 29.431 ± 0.413 | 8.043 ± 0.168 | 3.66× |
| File reopen and key hit | 100,000 | 3.652 ± 0.194 | 2.933 ± 0.132 | 1.25× |

## Steady-state SQL time

SQLite library 3.51.0 (`effafafbeea4`) and Blood SQLite (`4cf689bc80df`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.414 ± 0.004 | 0.286 ± 0.004 | 1.45× |
| Secondary index | 1,000 | 0.081 ± 0.002 | 0.053 ± 0.003 | 1.51× |
| Primary key ranges | 1,000 | 0.179 ± 0.004 | 0.118 ± 0.003 | 1.52× |
| Aggregate | 1,000 | 0.254 ± 0.004 | 0.041 ± 0.002 | 6.21× |
| Numeric filter | 1,000 | 0.273 ± 0.004 | 0.068 ± 0.003 | 4.03× |
| Text filter | 1,000 | 0.387 ± 0.005 | 0.093 ± 0.004 | 4.14× |
| Group by | 1,000 | 0.592 ± 0.009 | 0.124 ± 0.004 | 4.78× |
| Inner join | 1,000 | 0.240 ± 0.005 | 0.141 ± 0.003 | 1.71× |
| Sort with limit | 1,000 | 0.367 ± 0.005 | 0.093 ± 0.002 | 3.96× |
| Top 3 per team | 1,000 | 0.374 ± 0.004 | 0.066 ± 0.004 | 5.66× |
| Filtered aggregate | 1,000 | 0.186 ± 0.002 | 0.051 ± 0.003 | 3.68× |
| Date bucketing | 1,000 | 0.134 ± 0.001 | 0.032 ± 0.004 | 4.25× |
| JSON extraction | 1,000 | 0.220 ± 0.003 | 0.038 ± 0.003 | 5.85× |
| Bulk append | 1,000 | 0.134 ± 0.003 | 0.055 ± 0.003 | 2.43× |
| Small commits | 1,000 | 0.034 ± 0.003 | 0.032 ± 0.004 | 1.05× |
| Indexed update commit | 1,000 | 0.067 ± 0.004 | 0.040 ± 0.004 | 1.68× |
| Range delete commit | 1,000 | 0.038 ± 0.002 | 0.027 ± 0.003 | 1.42× |
| Update and delete rollback | 1,000 | 0.035 ± 0.003 | 0.033 ± 0.004 | 1.07× |
| Key hits and misses | 5,000 | 0.447 ± 0.008 | 0.285 ± 0.004 | 1.57× |
| Secondary index | 5,000 | 0.245 ± 0.006 | 0.082 ± 0.003 | 2.99× |
| Primary key ranges | 5,000 | 0.192 ± 0.007 | 0.113 ± 0.003 | 1.69× |
| Aggregate | 5,000 | 1.272 ± 0.021 | 0.095 ± 0.003 | 13.41× |
| Numeric filter | 5,000 | 1.337 ± 0.021 | 0.181 ± 0.006 | 7.39× |
| Text filter | 5,000 | 1.911 ± 0.017 | 0.304 ± 0.006 | 6.28× |
| Group by | 5,000 | 3.119 ± 0.020 | 0.329 ± 0.006 | 9.48× |
| Inner join | 5,000 | 0.250 ± 0.006 | 0.134 ± 0.002 | 1.87× |
| Sort with limit | 5,000 | 1.127 ± 0.008 | 0.160 ± 0.003 | 7.06× |
| Top 3 per team | 5,000 | 1.855 ± 0.018 | 0.121 ± 0.007 | 15.36× |
| Filtered aggregate | 5,000 | 0.932 ± 0.013 | 0.103 ± 0.004 | 9.01× |
| Date bucketing | 5,000 | 0.647 ± 0.010 | 0.067 ± 0.003 | 9.60× |
| JSON extraction | 5,000 | 1.084 ± 0.023 | 0.108 ± 0.003 | 10.00× |
| Bulk append | 5,000 | 0.177 ± 0.006 | 0.054 ± 0.005 | 3.30× |
| Small commits | 5,000 | 0.046 ± 0.002 | 0.034 ± 0.004 | 1.34× |
| Indexed update commit | 5,000 | 0.146 ± 0.005 | 0.058 ± 0.004 | 2.54× |
| Range delete commit | 5,000 | 0.075 ± 0.004 | 0.037 ± 0.002 | 2.06× |
| Update and delete rollback | 5,000 | 0.039 ± 0.001 | 0.035 ± 0.004 | 1.11× |
| Key hits and misses | 20,000 | 0.465 ± 0.004 | 0.300 ± 0.005 | 1.55× |
| Secondary index | 20,000 | 0.992 ± 0.012 | 0.248 ± 0.010 | 4.00× |
| Primary key ranges | 20,000 | 0.203 ± 0.005 | 0.121 ± 0.004 | 1.68× |
| Aggregate | 20,000 | 5.150 ± 0.049 | 0.340 ± 0.010 | 15.15× |
| Numeric filter | 20,000 | 5.482 ± 0.050 | 0.653 ± 0.007 | 8.39× |
| Text filter | 20,000 | 7.780 ± 0.053 | 1.206 ± 0.012 | 6.45× |
| Group by | 20,000 | 14.747 ± 0.114 | 1.181 ± 0.017 | 12.49× |
| Inner join | 20,000 | 0.267 ± 0.007 | 0.142 ± 0.004 | 1.88× |
| Sort with limit | 20,000 | 3.841 ± 0.018 | 0.381 ± 0.003 | 10.08× |
| Top 3 per team | 20,000 | 7.801 ± 0.073 | 0.368 ± 0.008 | 21.19× |
| Filtered aggregate | 20,000 | 4.247 ± 0.029 | 0.346 ± 0.007 | 12.27× |
| Date bucketing | 20,000 | 2.672 ± 0.015 | 0.229 ± 0.004 | 11.69× |
| JSON extraction | 20,000 | 4.323 ± 0.053 | 0.406 ± 0.005 | 10.66× |
| Bulk append | 20,000 | 0.266 ± 0.007 | 0.050 ± 0.003 | 5.36× |
| Small commits | 20,000 | 0.057 ± 0.004 | 0.036 ± 0.003 | 1.55× |
| Indexed update commit | 20,000 | 0.163 ± 0.009 | 0.062 ± 0.001 | 2.62× |
| Range delete commit | 20,000 | 0.098 ± 0.006 | 0.047 ± 0.001 | 2.06× |
| Update and delete rollback | 20,000 | 0.051 ± 0.003 | 0.039 ± 0.003 | 1.30× |
| Key hits and misses | 100,000 | 0.497 ± 0.004 | 0.359 ± 0.007 | 1.39× |
| Secondary index | 100,000 | 5.197 ± 0.029 | 2.868 ± 0.052 | 1.81× |
| Primary key ranges | 100,000 | 0.214 ± 0.006 | 0.174 ± 0.010 | 1.23× |
| Aggregate | 100,000 | 26.097 ± 0.205 | 5.259 ± 0.308 | 4.96× |
| Numeric filter | 100,000 | 26.959 ± 0.233 | 7.546 ± 0.421 | 3.57× |
| Text filter | 100,000 | 39.191 ± 0.365 | 13.979 ± 0.292 | 2.80× |
| Group by | 100,000 | 85.236 ± 0.361 | 14.185 ± 0.441 | 6.01× |
| Inner join | 100,000 | 0.277 ± 0.005 | 0.164 ± 0.002 | 1.69× |
| Sort with limit | 100,000 | 18.253 ± 0.298 | 3.359 ± 0.210 | 5.43× |
| Top 3 per team | 100,000 | 42.748 ± 0.382 | 3.767 ± 0.099 | 11.35× |
| Filtered aggregate | 100,000 | 24.631 ± 0.407 | 5.160 ± 0.440 | 4.77× |
| Date bucketing | 100,000 | 13.963 ± 0.084 | 2.261 ± 0.154 | 6.18× |
| JSON extraction | 100,000 | 21.945 ± 0.215 | 2.563 ± 0.092 | 8.56× |
| Bulk append | 100,000 | 0.646 ± 0.025 | 0.347 ± 0.024 | 1.86× |
| Small commits | 100,000 | 0.075 ± 0.006 | 0.060 ± 0.006 | 1.25× |
| Indexed update commit | 100,000 | 0.217 ± 0.008 | 0.096 ± 0.006 | 2.27× |
| Range delete commit | 100,000 | 0.142 ± 0.004 | 0.120 ± 0.004 | 1.19× |
| Update and delete rollback | 100,000 | 0.063 ± 0.004 | 0.051 ± 0.002 | 1.24× |
