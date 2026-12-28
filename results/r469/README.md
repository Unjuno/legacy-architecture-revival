# R469 · Fresh specifications under split planning

[Protocol](../../research/R469.md) 67dcebd · [Collection](meta.json)
2970008 · [Raw](runs.jsonl) · [Audit and estimates](summary.json)
9e59e91 · [Earlier fresh comparison](../r467/README.md)

**H09 robust advantage FAIL.** D's full-call gain replicated on
independent synthetic data. With 1024-row planning the same width
decisions cost more overall for D than C. The implementation-specific
comparison is inconclusive. No universal ranking follows.

|C / D planning rows|Mean C minus D ms per 65536|Adjusted interval|D wins / 24|Gate|
|---|---:|---|---:|---|
|4096 / 4096|40.17|22.89 to 57.46|21|PASS|
|2048 / 2048|−7.68|−21.88 to 6.74|10|UNCERTAIN|
|1024 / 1024|−19.35|−36.06 to −2.21|6|FAIL|
|2048 / 4096|−4.07|−18.83 to 10.97|11|UNCERTAIN|

At 40 µs per equivalent, D incurred 89.40 ms more modeled external
work and 31.57 ms training versus 0.06 ms for C setup. Changing
planning from 4096 to 1024 cut mean median C planning time from
170.13 to 116.86 ms while D rose from 11.60 to 17.15 ms.
This removed enough host savings to reverse the comparison.
The largest absolute mean gap is under 0.1% of modeled total.
The effect of chunking is measured. Its hardware cause is unknown.

All 1572864 distinct requests passed answer checks in every arm
and repeat. Widths agreed across chunk sizes within each policy.
A separate full-tape prefix audit reproduced observed work, checked
training separation and verified shuffle order. Reanalysis reproduced
summary.json byte for byte. Both R467 unit tests passed.

Retain C for this workload. Close the constant-width tuning line
for the 2× goal given [R466's acquisition floor](../r466/README.md)
and the dependence on planning implementation here. Prioritize a
different discrete structure with substantial removable execution
work and a strong classical comparator before further training.

## Design

All six arms process the same fresh inputs. C scores all 16 constant
widths with the survival matrices from R467. D emits one width per
request with a depth-eight CART trained on 4096 labeled specifications
per fit. Both put the higher-rate block first and use the same exact
stopping loop. Planning calls use 4096 (F), 2048 (B) or 1024 (Q)
rows. Split arms concatenate outputs before executing 4096 requests
together. No caching. Timing includes routing, concatenation, execution
and answer checks. Charge matrix construction or enumeration labels
and fitting once per repeat. Common synthetic generation, imports
and auditing excluded.

Twenty-four new fit IDs 46901–24, three repeats, 16 blocks per fit.
Per repeat shuffle the six arms in each block. Summary contrasts are
means of within-fit median paired lifetime differences, in ms.
Joint bootstrap over fits, 20000 draws, four central 98.75% intervals
targeting family 95%. The two F arms replicate R467's full-call
comparison. CB versus DF gives each policy its own prespecified
planning size. All contrasts share the same fits and tapes.

## Reproduction

From repo root on Linux with [recorded versions](meta.json).

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python scripts/r469.py /tmp/new469
python scripts/report_r469.py /tmp/new469
```

For analysis only, copy runs.jsonl and the 24 NPZ files to a new
directory and run the second command there. NPZ axes are block,
policy (C then D), request. Raw triples are planning ns, execution
ns and observed equivalents. Build charges in ns appear at block
zero. Summary stages are build, planning, execution and modeled
external cost in ms. Means of stage medians need not sum to paired
estimates. One Xeon Platinum 8573C core 0, reported 2300 MHz
uncontrolled, Python 3.12.14, NumPy 2.3.5 float64, sklearn 1.8.0
float32 prediction features, one thread. No measured external wait,
peak memory, energy, semantic generalization or H2 evidence.
