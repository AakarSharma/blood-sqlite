# Cost of replacing a file on macOS

macOS 26.5.2 on arm64, Python 3.8.18. Each size used 24 measured pairs after 4 warm-up pairs. The policy that runs first alternates. Both write the same fresh random bytes in each pair. Data generation and full readback checks run outside the timer.

This control measures the filesystem operations behind a synced replacement without starting either SQL engine. The same flush request applies to the file and directory. An unsupported request stops the experiment. These times include Python overhead and cannot be subtracted directly from an engine benchmark.

Values are median milliseconds ± median absolute deviation. Write includes opening the staged file. Rename includes closing it. Directory sync includes opening and closing the directory. Each total is timed directly, so column medians may not add up.

| KiB | Request | Write | File sync | Rename | Directory sync | Total |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 4 | `fsync` | 0.098 ± 0.027 | 0.069 ± 0.023 | 0.122 ± 0.025 | 0.020 ± 0.004 | 0.334 ± 0.074 |
| 4 | `F_FULLFSYNC` | 0.089 ± 0.033 | 3.772 ± 0.260 | 0.235 ± 0.048 | 3.732 ± 0.097 | 7.876 ± 0.349 |
| 4096 | `fsync` | 0.269 ± 0.012 | 0.550 ± 0.015 | 0.107 ± 0.014 | 0.014 ± 0.001 | 0.931 ± 0.029 |
| 4096 | `F_FULLFSYNC` | 0.276 ± 0.013 | 4.370 ± 0.148 | 0.166 ± 0.008 | 3.753 ± 0.096 | 8.314 ± 0.424 |
