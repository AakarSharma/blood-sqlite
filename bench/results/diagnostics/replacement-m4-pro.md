# Cost of replacing a file on macOS

macOS 26.5.2 on arm64, Python 3.8.18. Each size used 24 measured pairs after 4 warm-up pairs. The policy that runs first alternates. Both write the same fresh random bytes in each pair. Data generation and full readback checks run outside the timer.

This control measures the filesystem operations behind a synced replacement without starting either SQL engine. The same flush request applies to the file and directory. An unsupported request stops the experiment. These times include Python overhead and cannot be subtracted directly from an engine benchmark.

Values are median milliseconds ± median absolute deviation. Write includes opening the staged file. Rename includes closing it. Directory sync includes opening and closing the directory. Each total is timed directly, so column medians may not add up.

| KiB | Request | Write | File sync | Rename | Directory sync | Total |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 4 | `fsync` | 0.145 ± 0.042 | 0.070 ± 0.018 | 0.185 ± 0.055 | 0.024 ± 0.005 | 0.436 ± 0.114 |
| 4 | `F_FULLFSYNC` | 0.128 ± 0.046 | 3.770 ± 0.740 | 0.279 ± 0.072 | 3.693 ± 0.745 | 7.898 ± 0.786 |
| 4096 | `fsync` | 0.294 ± 0.022 | 0.569 ± 0.018 | 0.118 ± 0.018 | 0.015 ± 0.002 | 1.029 ± 0.048 |
| 4096 | `F_FULLFSYNC` | 0.287 ± 0.017 | 4.871 ± 0.786 | 0.361 ± 0.139 | 3.628 ± 0.375 | 9.291 ± 0.966 |
