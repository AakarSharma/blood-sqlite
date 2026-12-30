# Complete suite with ordinary fsync requested on macOS

Blood had a lower median in **153 of 157 cases**. This is a separate run from the [default comparison](../upstream-m4-pro.md). SQLite keeps its default `fullfsync=OFF`. Blood runs with [`--sync fsync`](../../../docs/file-format.md#flush-policy), requesting ordinary fsync on both the staged file and its parent directory. This mode gives up the extra drive-cache flush request of Blood's macOS default. All in-memory commands stay unchanged. Each timing was collected again, including reads and in-memory workloads. The two commit protocols provide different recovery guarantees.

Measured on Darwin arm64. Each cell shows median milliseconds ± median absolute deviation over 10 measured pairs after 2 warm-up pairs.

The ratio divides the reference median by the candidate median. A ratio above 1 favors the candidate.

Git revision `49330a482b7b` with a clean working tree.

## CLI wall time

SQLite CLI 3.55.0 (`34fc8403d2db`) and Blood SQLite (`1abd4f855ec2`). Each sample includes CLI launch, SQL input and captured output. Fixture preparation and post-exit checks run outside the clock. File cases use the operating system's normal cache.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Startup and constant query | — | 2.255 ± 0.028 | 2.101 ± 0.033 | 1.07× |
| Memory bulk insert | 1,000 | 2.903 ± 0.067 | 2.416 ± 0.069 | 1.20× |
| File bulk create | 1,000 | 3.273 ± 0.096 | 2.840 ± 0.065 | 1.15× |
| File bulk append | 1,000 | 3.315 ± 0.270 | 2.825 ± 0.069 | 1.17× |
| File small commits | 1,000 | 3.699 ± 0.112 | 3.243 ± 0.052 | 1.14× |
| File indexed update commit | 1,000 | 2.889 ± 0.052 | 2.686 ± 0.096 | 1.08× |
| File range delete commit | 1,000 | 2.835 ± 0.095 | 2.617 ± 0.063 | 1.08× |
| File update and delete rollback | 1,000 | 2.771 ± 0.078 | 2.342 ± 0.050 | 1.18× |
| File key hits and misses | 1,000 | 4.290 ± 0.027 | 2.773 ± 0.060 | 1.55× |
| File secondary index | 1,000 | 2.756 ± 0.074 | 2.391 ± 0.039 | 1.15× |
| File primary key ranges | 1,000 | 3.043 ± 0.074 | 2.411 ± 0.047 | 1.26× |
| File aggregate | 1,000 | 2.778 ± 0.036 | 2.381 ± 0.030 | 1.17× |
| File numeric filter | 1,000 | 2.827 ± 0.047 | 2.410 ± 0.024 | 1.17× |
| File text filter | 1,000 | 2.947 ± 0.030 | 2.477 ± 0.060 | 1.19× |
| File group by | 1,000 | 3.113 ± 0.038 | 2.440 ± 0.052 | 1.28× |
| File inner join | 1,000 | 3.054 ± 0.031 | 2.422 ± 0.032 | 1.26× |
| File sort with limit | 1,000 | 2.917 ± 0.048 | 2.430 ± 0.066 | 1.20× |
| File top 3 per team | 1,000 | 2.900 ± 0.040 | 2.400 ± 0.019 | 1.21× |
| File filtered aggregate | 1,000 | 2.697 ± 0.029 | 2.370 ± 0.036 | 1.14× |
| File date bucketing | 1,000 | 2.693 ± 0.043 | 2.329 ± 0.059 | 1.16× |
| File json extraction | 1,000 | 2.791 ± 0.099 | 2.426 ± 0.120 | 1.15× |
| File reopen and key hit | 1,000 | 2.436 ± 0.062 | 2.288 ± 0.031 | 1.06× |
| Memory bulk insert | 5,000 | 4.747 ± 0.086 | 3.559 ± 0.074 | 1.33× |
| File bulk create | 5,000 | 5.251 ± 0.078 | 4.078 ± 0.110 | 1.29× |
| File bulk append | 5,000 | 3.391 ± 0.091 | 2.879 ± 0.054 | 1.18× |
| File small commits | 5,000 | 3.918 ± 0.093 | 3.504 ± 0.065 | 1.12× |
| File indexed update commit | 5,000 | 3.126 ± 0.068 | 2.842 ± 0.046 | 1.10× |
| File range delete commit | 5,000 | 2.947 ± 0.049 | 2.790 ± 0.027 | 1.06× |
| File update and delete rollback | 5,000 | 2.907 ± 0.068 | 2.410 ± 0.037 | 1.21× |
| File key hits and misses | 5,000 | 4.331 ± 0.084 | 2.755 ± 0.049 | 1.57× |
| File secondary index | 5,000 | 2.998 ± 0.035 | 2.512 ± 0.022 | 1.19× |
| File primary key ranges | 5,000 | 3.068 ± 0.087 | 2.456 ± 0.056 | 1.25× |
| File aggregate | 5,000 | 3.758 ± 0.099 | 2.564 ± 0.102 | 1.47× |
| File numeric filter | 5,000 | 3.742 ± 0.042 | 2.632 ± 0.034 | 1.42× |
| File text filter | 5,000 | 4.329 ± 0.020 | 2.789 ± 0.073 | 1.55× |
| File group by | 5,000 | 5.501 ± 0.026 | 2.659 ± 0.027 | 2.07× |
| File inner join | 5,000 | 3.138 ± 0.073 | 2.528 ± 0.060 | 1.24× |
| File sort with limit | 5,000 | 3.594 ± 0.036 | 2.594 ± 0.045 | 1.39× |
| File top 3 per team | 5,000 | 4.147 ± 0.084 | 2.545 ± 0.038 | 1.63× |
| File filtered aggregate | 5,000 | 3.387 ± 0.040 | 2.539 ± 0.048 | 1.33× |
| File date bucketing | 5,000 | 3.120 ± 0.056 | 2.513 ± 0.078 | 1.24× |
| File json extraction | 5,000 | 3.431 ± 0.028 | 2.543 ± 0.056 | 1.35× |
| File reopen and key hit | 5,000 | 2.720 ± 0.288 | 2.536 ± 0.214 | 1.07× |
| Memory bulk insert | 20,000 | 12.138 ± 0.046 | 7.929 ± 0.020 | 1.53× |
| File bulk create | 20,000 | 13.784 ± 0.561 | 9.879 ± 0.573 | 1.40× |
| File bulk append | 20,000 | 4.002 ± 0.085 | 3.479 ± 0.033 | 1.15× |
| File small commits | 20,000 | 4.312 ± 0.063 | 4.602 ± 0.070 | 0.94× |
| File indexed update commit | 20,000 | 3.987 ± 0.378 | 3.901 ± 0.383 | 1.02× |
| File range delete commit | 20,000 | 3.568 ± 0.111 | 3.539 ± 0.100 | 1.01× |
| File update and delete rollback | 20,000 | 3.141 ± 0.125 | 2.504 ± 0.047 | 1.25× |
| File key hits and misses | 20,000 | 4.845 ± 0.063 | 2.902 ± 0.034 | 1.67× |
| File secondary index | 20,000 | 4.277 ± 0.094 | 3.084 ± 0.034 | 1.39× |
| File primary key ranges | 20,000 | 3.183 ± 0.063 | 2.567 ± 0.026 | 1.24× |
| File aggregate | 20,000 | 7.310 ± 0.056 | 2.992 ± 0.056 | 2.44× |
| File numeric filter | 20,000 | 7.704 ± 0.048 | 3.723 ± 0.035 | 2.07× |
| File text filter | 20,000 | 9.866 ± 0.068 | 4.235 ± 0.115 | 2.33× |
| File group by | 20,000 | 16.456 ± 0.124 | 3.640 ± 0.046 | 4.52× |
| File inner join | 20,000 | 3.247 ± 0.043 | 2.550 ± 0.024 | 1.27× |
| File sort with limit | 20,000 | 6.142 ± 0.159 | 3.150 ± 0.108 | 1.95× |
| File top 3 per team | 20,000 | 11.077 ± 0.237 | 3.931 ± 0.124 | 2.82× |
| File filtered aggregate | 20,000 | 7.135 ± 0.290 | 3.480 ± 0.322 | 2.05× |
| File date bucketing | 20,000 | 5.265 ± 0.057 | 3.030 ± 0.055 | 1.74× |
| File json extraction | 20,000 | 6.667 ± 0.067 | 3.300 ± 0.046 | 2.02× |
| File reopen and key hit | 20,000 | 2.558 ± 0.044 | 2.349 ± 0.056 | 1.09× |
| Memory bulk insert | 100,000 | 56.566 ± 0.496 | 31.482 ± 0.300 | 1.80× |
| File bulk create | 100,000 | 59.201 ± 0.243 | 34.601 ± 0.192 | 1.71× |
| File bulk append | 100,000 | 7.565 ± 0.447 | 6.681 ± 0.164 | 1.13× |
| File small commits | 100,000 | 4.930 ± 0.058 | 17.420 ± 1.959 | 0.28× |
| File indexed update commit | 100,000 | 5.096 ± 0.174 | 6.737 ± 0.080 | 0.76× |
| File range delete commit | 100,000 | 5.032 ± 0.108 | 6.685 ± 0.088 | 0.75× |
| File update and delete rollback | 100,000 | 3.921 ± 0.064 | 3.174 ± 0.081 | 1.24× |
| File key hits and misses | 100,000 | 4.827 ± 0.052 | 3.152 ± 0.080 | 1.53× |
| File secondary index | 100,000 | 16.940 ± 0.070 | 5.402 ± 0.085 | 3.14× |
| File primary key ranges | 100,000 | 3.445 ± 0.092 | 2.795 ± 0.063 | 1.23× |
| File aggregate | 100,000 | 28.316 ± 0.195 | 5.581 ± 0.094 | 5.07× |
| File numeric filter | 100,000 | 31.458 ± 0.387 | 9.113 ± 0.189 | 3.45× |
| File text filter | 100,000 | 42.870 ± 0.494 | 11.877 ± 0.170 | 3.61× |
| File group by | 100,000 | 101.250 ± 0.729 | 8.800 ± 0.244 | 11.51× |
| File inner join | 100,000 | 3.502 ± 0.021 | 2.763 ± 0.035 | 1.27× |
| File sort with limit | 100,000 | 21.416 ± 0.124 | 6.152 ± 0.095 | 3.48× |
| File top 3 per team | 100,000 | 45.651 ± 0.192 | 6.112 ± 0.178 | 7.47× |
| File filtered aggregate | 100,000 | 31.493 ± 0.912 | 6.672 ± 0.391 | 4.72× |
| File date bucketing | 100,000 | 20.668 ± 0.626 | 5.762 ± 0.276 | 3.59× |
| File json extraction | 100,000 | 23.324 ± 0.142 | 7.459 ± 0.100 | 3.13× |
| File reopen and key hit | 100,000 | 2.785 ± 0.047 | 2.614 ± 0.023 | 1.07× |

## Steady-state SQL time

SQLite library 3.55.0 (`a5b51c3813d5`) and Blood SQLite (`1abd4f855ec2`). Each sample times SQL parsing, execution and output formatting against a populated in-memory database. Process startup, data loading and flushing stdout run outside the clock.

| Workload | Events | SQLite (ms) | Blood SQLite (ms) | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Key hits and misses | 1,000 | 0.322 ± 0.002 | 0.262 ± 0.001 | 1.23× |
| Secondary index | 1,000 | 0.080 ± 0.001 | 0.050 ± 0.001 | 1.59× |
| Primary key ranges | 1,000 | 0.216 ± 0.002 | 0.115 ± 0.002 | 1.89× |
| Aggregate | 1,000 | 0.230 ± 0.003 | 0.037 ± 0.001 | 6.25× |
| Numeric filter | 1,000 | 0.245 ± 0.001 | 0.060 ± 0.001 | 4.06× |
| Text filter | 1,000 | 0.369 ± 0.002 | 0.084 ± 0.001 | 4.37× |
| Group by | 1,000 | 0.565 ± 0.003 | 0.120 ± 0.004 | 4.71× |
| Inner join | 1,000 | 0.280 ± 0.002 | 0.136 ± 0.002 | 2.06× |
| Sort with limit | 1,000 | 0.335 ± 0.004 | 0.091 ± 0.002 | 3.67× |
| Top 3 per team | 1,000 | 0.339 ± 0.002 | 0.063 ± 0.003 | 5.40× |
| Filtered aggregate | 1,000 | 0.172 ± 0.001 | 0.048 ± 0.001 | 3.60× |
| Date bucketing | 1,000 | 0.129 ± 0.002 | 0.028 ± 0.002 | 4.58× |
| JSON extraction | 1,000 | 0.200 ± 0.002 | 0.032 ± 0.001 | 6.24× |
| Bulk append | 1,000 | 0.140 ± 0.001 | 0.053 ± 0.002 | 2.62× |
| Small commits | 1,000 | 0.036 ± 0.001 | 0.028 ± 0.001 | 1.28× |
| Indexed update commit | 1,000 | 0.070 ± 0.001 | 0.033 ± 0.002 | 2.11× |
| Range delete commit | 1,000 | 0.042 ± 0.001 | 0.022 ± 0.001 | 1.89× |
| Update and delete rollback | 1,000 | 0.041 ± 0.001 | 0.029 ± 0.002 | 1.40× |
| Key hits and misses | 5,000 | 0.347 ± 0.011 | 0.260 ± 0.002 | 1.34× |
| Secondary index | 5,000 | 0.260 ± 0.004 | 0.083 ± 0.002 | 3.15× |
| Primary key ranges | 5,000 | 0.223 ± 0.006 | 0.115 ± 0.003 | 1.94× |
| Aggregate | 5,000 | 1.156 ± 0.022 | 0.092 ± 0.001 | 12.57× |
| Numeric filter | 5,000 | 1.214 ± 0.006 | 0.174 ± 0.003 | 6.97× |
| Text filter | 5,000 | 1.800 ± 0.014 | 0.296 ± 0.004 | 6.08× |
| Group by | 5,000 | 2.945 ± 0.025 | 0.309 ± 0.007 | 9.52× |
| Inner join | 5,000 | 0.287 ± 0.005 | 0.135 ± 0.002 | 2.13× |
| Sort with limit | 5,000 | 1.027 ± 0.015 | 0.156 ± 0.002 | 6.60× |
| Top 3 per team | 5,000 | 1.654 ± 0.024 | 0.115 ± 0.004 | 14.44× |
| Filtered aggregate | 5,000 | 0.836 ± 0.009 | 0.099 ± 0.004 | 8.44× |
| Date bucketing | 5,000 | 0.598 ± 0.009 | 0.061 ± 0.002 | 9.79× |
| JSON extraction | 5,000 | 0.993 ± 0.007 | 0.104 ± 0.003 | 9.53× |
| Bulk append | 5,000 | 0.172 ± 0.002 | 0.045 ± 0.003 | 3.81× |
| Small commits | 5,000 | 0.049 ± 0.003 | 0.029 ± 0.002 | 1.67× |
| Indexed update commit | 5,000 | 0.142 ± 0.005 | 0.048 ± 0.002 | 2.99× |
| Range delete commit | 5,000 | 0.078 ± 0.004 | 0.029 ± 0.002 | 2.72× |
| Update and delete rollback | 5,000 | 0.048 ± 0.003 | 0.033 ± 0.003 | 1.48× |
| Key hits and misses | 20,000 | 0.365 ± 0.007 | 0.267 ± 0.004 | 1.37× |
| Secondary index | 20,000 | 1.031 ± 0.006 | 0.239 ± 0.003 | 4.32× |
| Primary key ranges | 20,000 | 0.237 ± 0.006 | 0.116 ± 0.003 | 2.05× |
| Aggregate | 20,000 | 4.608 ± 0.067 | 0.330 ± 0.010 | 13.98× |
| Numeric filter | 20,000 | 4.859 ± 0.009 | 0.643 ± 0.003 | 7.56× |
| Text filter | 20,000 | 7.321 ± 0.041 | 1.179 ± 0.007 | 6.21× |
| Group by | 20,000 | 13.790 ± 0.074 | 1.118 ± 0.024 | 12.33× |
| Inner join | 20,000 | 0.306 ± 0.001 | 0.139 ± 0.004 | 2.21× |
| Sort with limit | 20,000 | 3.392 ± 0.030 | 0.373 ± 0.006 | 9.08× |
| Top 3 per team | 20,000 | 6.854 ± 0.013 | 0.360 ± 0.006 | 19.06× |
| Filtered aggregate | 20,000 | 3.840 ± 0.029 | 0.343 ± 0.010 | 11.21× |
| Date bucketing | 20,000 | 2.471 ± 0.007 | 0.215 ± 0.004 | 11.50× |
| JSON extraction | 20,000 | 4.017 ± 0.035 | 0.396 ± 0.004 | 10.15× |
| Bulk append | 20,000 | 0.280 ± 0.003 | 0.051 ± 0.003 | 5.51× |
| Small commits | 20,000 | 0.059 ± 0.003 | 0.037 ± 0.003 | 1.58× |
| Indexed update commit | 20,000 | 0.169 ± 0.005 | 0.059 ± 0.004 | 2.87× |
| Range delete commit | 20,000 | 0.107 ± 0.002 | 0.044 ± 0.003 | 2.44× |
| Update and delete rollback | 20,000 | 0.057 ± 0.002 | 0.036 ± 0.004 | 1.58× |
| Key hits and misses | 100,000 | 0.358 ± 0.006 | 0.324 ± 0.009 | 1.10× |
| Secondary index | 100,000 | 5.281 ± 0.057 | 2.350 ± 0.067 | 2.25× |
| Primary key ranges | 100,000 | 0.241 ± 0.004 | 0.140 ± 0.003 | 1.72× |
| Aggregate | 100,000 | 23.527 ± 0.453 | 4.323 ± 0.179 | 5.44× |
| Numeric filter | 100,000 | 24.723 ± 0.040 | 5.652 ± 0.027 | 4.37× |
| Text filter | 100,000 | 37.257 ± 0.234 | 11.060 ± 0.208 | 3.37× |
| Group by | 100,000 | 95.485 ± 0.740 | 10.338 ± 0.149 | 9.24× |
| Inner join | 100,000 | 0.309 ± 0.005 | 0.152 ± 0.003 | 2.04× |
| Sort with limit | 100,000 | 15.909 ± 0.181 | 2.860 ± 0.010 | 5.56× |
| Top 3 per team | 100,000 | 41.986 ± 0.187 | 2.952 ± 0.031 | 14.22× |
| Filtered aggregate | 100,000 | 26.323 ± 0.220 | 3.384 ± 0.219 | 7.78× |
| Date bucketing | 100,000 | 15.950 ± 0.294 | 2.041 ± 0.028 | 7.81× |
| JSON extraction | 100,000 | 20.128 ± 0.142 | 2.326 ± 0.020 | 8.65× |
| Bulk append | 100,000 | 0.639 ± 0.013 | 0.364 ± 0.013 | 1.75× |
| Small commits | 100,000 | 0.065 ± 0.002 | 0.047 ± 0.002 | 1.38× |
| Indexed update commit | 100,000 | 0.222 ± 0.003 | 0.093 ± 0.005 | 2.39× |
| Range delete commit | 100,000 | 0.154 ± 0.004 | 0.117 ± 0.003 | 1.32× |
| Update and delete rollback | 100,000 | 0.069 ± 0.002 | 0.047 ± 0.002 | 1.45× |
