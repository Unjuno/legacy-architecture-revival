# R291 · Saving search time did not recover the language

**H06 UNCERTAIN, H08 FAIL on recovery, H09 FAIL.** All 384 direct
tables ran, zero were equivalent by product traversal. Keep consensus
for this passive budget. It also falls short of 95% word accuracy.

|Route|Exact /384|Word %|Local ms|100 streams, one task ms|100 streams, shared ms|10000 streams, shared ms|
|---|---:|---:|---:|---:|---:|---:|
|F first minimum|146|88.83|3.840|926.43|15.55|464.35|
|C slot consensus|146|89.92|3.962|926.43|15.54|451.75|
|A learned tie score|145|88.85|4.008|8841.32|78.57|629.04|
|D direct slots|0|64.67|0.434|7919.26|67.13|549.23|

A fixed 23 and broke 24 exact outcomes versus C, leaving 337 unchanged.
The three A−C intervals span zero. Even the most favorable block upper
limit for D−C was −23.44 pp. Post hoc, D disagreed with 4883 of 15360
noisy answers versus 632 for each search method, losing to C on all
384 tasks. The independent slot decoder enforces reachability but
does not enforce agreement with observations. This failure already
appears on short observed words. It cannot be attributed solely to
long-word extrapolation. Next test constrained joint decoding with
a fixed proposal budget against empirical proposals on fresh topologies.

## Accounting and reproduction

Run `bash scripts/replay_r291.sh /tmp/new291` on Linux x86 AVX2/POPCNT
with CPython headers, GCC/G++ 14.2.0, scipy 1.17.0, sklearn 1.8.0 and
versions in meta.json. [Registration](../../research/R291.md).
Single pinned thread, uncontrolled clock, float32 network, float64
tie scores and 11-byte uint8 tables. One resident R290 stream contains
1024 length-70 words. Five shuffled calls per table reuse the stream.
No runtime model calls. All labels checked against scalar execution.
Independent product and packed count checks passed for 1536 tables.
Training topology exclusion passed. No new peak, power or H1–3 test.

Raw times are ns. Local means include synthetic acquisition, scan where
used, forward, decoding and format checks. Totals are scenarios, adding
fixed costs divided by 1 or 128 and the five-call mean times stream count.
Each route pays reader setup. F/C/A each pay catalogue setup and scan.
A/D each pay [R181](../r181/meta.json) data and fit times plus current
load. Historical times are conditional inputs. D saved 3.53 ms locally
but paid about 7 more seconds fixed than C. No quality-qualified payback.
The common reader makes serving differences especially sensitive to
timing noise. No claim that identical kernels have different intrinsic
cost. Excludes compilation, imports, human work, evaluation oracle and
transport. See summary.json for ranges, medians and paired intervals.
