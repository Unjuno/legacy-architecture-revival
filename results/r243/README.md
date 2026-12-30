# R243 | Faster offline disagreement scoring

**PASS for implementation only** under [44d309e](../../research/R243.md).
All 768 probe streams matched byte for byte. Every timed score and
selection agreed with the independently checked [R242](../r242/README.md)
reference. Seven malformed inputs were rejected. R242's accuracy tradeoff
and UNCERTAIN decision stand. H1–3 receive no new decision.

|Panel|NumPy ms|C + choices ms|C + bulk ms|Bulk prep ms|Bulk kernel ms|Paired speedup [95%]|
|---|---:|---:|---:|---:|---:|---:|
|24201|931.91|335.71|264.10|113.29|150.89|3.65 [3.12,4.00]|
|24202|851.10|311.32|217.01|102.27|113.91|3.96 [3.60,4.15]|
|24203|915.82|332.30|227.23|97.01|124.49|3.95 [3.82,4.48]|

Medians per 256 banks. Preparation includes decoding and probe draws.
Kernel includes validation, ctypes dispatch, integer voting and Python
division. Totals include ranking, timing instrumentation and selection.
Separate medians need not sum. NumPy component zeros mean uninstrumented.
CPython binary choices use the high bit of the first of two random words.
Bulk extraction relies on that implementation, so keep the stream check.
The choices control also changes input storage to bytes.

The sum of panel medians fell from 2.699 to 0.708 s. Even zero scoring
time would leave 4.255 s of recorded R242 probe-policy construction
components versus 3.905 s for ties. This subtraction holds other recorded
work fixed. It is neither a new full build measurement nor a lower bound
on alternative compilers. Keep ties as the cost baseline. Next return to
the R238 teacher comparison and measure how acquisition changes majority
frequency, teacher utility and the opportunity for inference savings.

Run `bash scripts/replay_r243.sh /tmp/new-r243` from the repository root.
See meta.json for versions and host. Single CPU thread, uncontrolled clocks,
GCC -O3, byte transitions, uint64 counts. Round zero warms each method.
summary.json stores minimum, median and maximum ns and 10,000 paired
bootstrap draws summarized by interval. Six orders on one host give limited
timing evidence. Reanalysis reproduced summary.json byte for byte.
