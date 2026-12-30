# R277 · A tie-only selector has too little headroom

**H06 and H08 FAIL in this pilot.** Keep first minimum as the low-cost
default. Even selecting the most accurate tied minimum with access to
the target would gain only 0.05817 pp on these 1,536 fresh synthetic
tasks. Only 27 ties remained and 16 allowed improvement. Allowing all
16 candidates raises this sample ceiling to 0.21370 pp on 50 improvable
tasks. This post hoc diagnostic maximizes exact length-70 agreement
separately on each observed shortlist. It does not bound other inputs
or changed acquisition policies. Next test whether relaxing the loss
constraint can recover that margin against a matched classical vote.

|Readout|Accuracy %|Exact structures|Mean build ms|Readout µs|
|---|---:|---:|---:|---:|
|First minimum|99.6204|1469|6.879|8.98|
|Learned tie selection|99.6182|1470|6.887|17.36|
|One-pass ridge output|57.8894|0|6.961|91.03|
|R250 compilation|99.6379|1469|7.048|177.48|

Assistance improved 10 tasks, hurt 8 and left 1518 unchanged.
Its paired accuracy difference was −0.0022 pp [−0.0562, +0.0494],
below the +0.1 pp target. Direct generation lost 41.73 pp
[−42.68, −40.79]. Only 90.82% of generated tables reached all five
states [88.90%, 92.44%]. Every output executed, including those with
unreachable states. The decoder independently chooses destinations
and flags, with no global consistency constraint. These failures
apply to this representation and ridge training regime. H1–3 NOT_RUN.

## Costs and scope

All arms use identical noisy observations. The shared adaptive question
policy constructs a classical shortlist even when the decoder ignores
it. Build means combine that measured common path with each readout
and amortize 696.86 ms initialization across 1536 tasks. A single
FP64 fit including reading archived data took 282.71 ms, adding
0.184 ms per task if shared across 1536 tasks or 282.71 ms for one.
Weights occupy 225280 bytes before serialization. Original synthetic
training acquisition is additional, see R273 and R276. Neither learned
route saved mean build time before training charges. All deploy
11-byte tables with no model calls at execution. Serving latency,
peak memory, energy and maintenance costs were not measured.
Compilation runs first, other readouts rotate. Small timing gaps
from this shared run are descriptive. One pinned CPU, uncontrolled
clock, batch one at build, NumPy FP64, GCC -O3 AVX2 POPCNT integer
acquisition. Logging, source compilation and offline audit excluded.

## Reproduction

[Protocol d0f6fe9](../../research/R277.md) · runner 73fbb79 ·
[raw](runs.jsonl) · [summary](summary.json) · [environment](meta.json)
· [weights](weights.npy) · [diagnostic](oracle.txt).

Run with assertions enabled in fresh directories.

```bash
bash scripts/replay_r277.sh /tmp/new-r277
python scripts/r277_oracle.py /tmp/new-r277
bash scripts/replay_r277.sh /tmp/new-r277-off --classical
```

Training uses 3072 archived tasks. Evaluation uses three new seeds
with 512 disjoint canonical transition topologies each. All binary
words of length 70 receive equal weight via exact product counts.
Intervals are central 98.33%, using 20000 paired draws within seeds
and Wilson for reachability. Uncertainty is conditional on one fit.
The scalar audit regenerated targets and checked evidence, final
losses, banks, compiled tables, learned scores via signed row sums,
tie decisions and reachability. It does not re-enumerate the catalogue.
The summary reproduced byte for byte.

[Classical-only replay](off/summary.json) reproduced all targets, evidence, banks, compiled and first-minimum tables without loading learned weights.
