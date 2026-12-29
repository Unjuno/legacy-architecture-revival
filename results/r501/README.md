# R501 · Exact terminal imitation and the cost of running it

**PASS for this narrow H3 execution contrast.** The learned decoder
copies an available table. All three exports equal that original
byte for byte. Keep the original when available. There is no gain
from fitting this MLP. H1 and H2 remain untested by this experiment.

[Registration](../../research/R501.md) 9b4d2371 · [fit](../../scripts/fit_r501.py)
d486dffe · [native runtime](../../scripts/r501.cpp) 7267e6ca ·
[blocks](blocks.jsonl) · [summary](summary.json) · [host](meta.json)

|Route|Bytes|Median ns/attempt|Attempts/s|Median peak KiB|
|---|---:|---:|---:|---:|
|Existing R500 compact|3869|191.22|5229588|2252|
|Online MLP|67469|886.43|1128117|2368|
|MLP tabulated|3869|193.71|5162277|2252|

Median paired online/table latency ratio 4.768, rank interval
4.405–5.105. Direct and tabulated execute identical code and data.
Their small timing difference reflects measurement variation. One
CPU, batch one, GCC 14.2, unmanaged clock, integer controller and
float32 network. The load path includes temporary weight copies
in process high water. No comparison to R500's Python speed.

## Interpretation and checks

The online artifact stores common probes, original byte offsets in
units of the 35-byte R500 record layout, 105 shortened 19-byte
records without terminal answers, and 16320 float weights. The hidden
activation adds two embedding rows then applies ReLU. A dense layer
picks one of 48 orders or hold. Full-batch training on all 1680
record/suffix pairs reached unit margin after 67, 65 and 64 updates.
This is exhaustive imitation with no held-out structures. Independent
float64 replay and native float32 export both match every action.
The Python reference also matches native probe and action bytes
on 4128 ticket-boundary paths per model with a valid tie guard.

All routes agree on block checksums, 836408 correct adoptions,
7900 wrong and 842976 correct downstream comparisons over 1376256
fresh attempts. The downstream probe cycles through 13 canonical
nonzero sign vectors. A hold scores zero credit and an incorrect
order can still give the right comparison. Exact R499 quality
transfers in the declared finite model by identity. The timing
sample uses independent 5% reversals only. No language evaluation,
learned query selection or high-performance teacher is involved.

## Incremental time from an available R500 payload

[Cost estimates](cost.json) add median preparation and fit for
learned arms, in-memory tabulation where applicable, one median
load and median warm time times attempts. Units are milliseconds.

|Attempts|Direct|Online|Tabulated|
|---:|---:|---:|---:|
|100|0.078|229.402|230.006|
|10000|1.971|238.177|231.924|
|1000000|191.278|1115.746|423.700|

These are projections, excluding process startup, executable builds,
weight writes, validation, test input generation and shared upstream
policy discovery ([R495](../r495/README.md), [R499](../r499/README.md),
[R500](../r500/README.md)). Order draws and noise masks are prepared
before timing. Private ticket draw, callbacks, decoding, one downstream
query and scoring are timed. Next test generation where no action
table is available, holding out entire task families.

## Replay on little-endian Linux

Python 3.12.14, NumPy 2.3.5. Use a fresh directory. The last command
also works directly on the published directory.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    taskset -c 0 python scripts/fit_r501.py /tmp/new501
    g++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/r501.cpp -o /tmp/r501
    python -S scripts/r501.py /tmp/new501 /tmp/r501
    python scripts/audit_r501.py /tmp/new501
