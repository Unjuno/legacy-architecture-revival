# R869–871 | When to stop patching compiled requests

[Update design](../../research/R869.md) · [Results](summary.json) ·
[Routing](../../research/R870.md) · [Results](../r870/summary.json) ·
[Monitoring](../../research/R871.md) · [Results](../r871/summary.json)

Patch a private output bank when a small, scattered subset of the
175 requests changes. Prefer graph adjacency at high churn. A small
sample can choose between them when positions are exchangeable. This
depends on the input order and access to two lists before the first
answer. No neural teacher, memory or general streaming claim.

## R869 | Price of finding the changes

Mean panel µs across 64 seeds. A panel contains 16 graphs with one
shared set of R868 learned cutoffs. Every method includes posterior
acquisition once. Patching scans the complete new ordered list for
each of 15 revisions. No delta supplied. Equal triples use fresh tuple
objects. For each changed position, XOR its bit out of the old causes
and into the new causes. Shared causes toggle twice. Positions outside
the edit set retain their bits. Every patched index matched rebuilding.

|Edits per revision|Direct|Rebuild|Patch|Patch savings vs direct|
|---:|---:|---:|---:|---:|
|0|561|1065|329|41.3%|
|1|573|1040|348|39.3%|
|4|566|1031|373|34.0%|
|16|571|1059|493|13.7%|
|64|556|1047|954|−71.6%|

**PASS** at four edits, 34.0% [32.4,35.7] vs direct and 63.8%
[63.1,64.5] vs unconditional rebuild. The zero-edit rebuild is a
diagnostic. These sparse levels do not identify the exact crossover.
Per revision work includes a linear list scan plus big-integer updates
for the affected causes. Reordering is charged as positional change.

## R870 | Select once

Pick patch if at most two of positions 0–15 differ on revision one.
On the stationary 50/50 mixture of 4 and 64 edits this took 456 µs
versus 546 direct and 657 always patch. **PASS** with 16.4% [15.4,17.5]
and 30.5% [29.0,32.2] savings. The descriptive per-panel minimum was
453 µs. Low and high panels were perfectly separated on this draw.
When churn rose after seven revisions, the stale choice took 676 µs
vs 543 direct. There is no guarantee on edits concentrated outside
the sample. This is a fixed heuristic, not learned method selection.

## R871 | Monitor until the first high sample

Fresh data. After switching, discard the compiled bank and use direct
evaluation for the rest of the panel. On rising churn, monitoring used
519 µs vs 718 one-shot and 575 direct. Savings vs one-shot were 27.7%
[25.7,29.5]. On the stationary mixture monitoring took 494 µs vs 480,
a 2.8% overhead (savings interval −9.3 to +2.0%). Both gates **PASS**.
On falling churn the policy cannot resume patching and took 567 µs
vs 568 one-shot. The two routing studies use different implementations
and independent inputs. Compare treatments within each study.
Next stress clustered edits and compare deterministic sampling against
a rotating sample with the same number of comparisons.

## Reproduction

Runners 76f667d8, 7a15f6a0 and 70f42386. Linux AMD EPYC 9V74,
uncontrolled clock, CPU 2, CPython 3.12.14 integer masks, float64
posterior, NumPy 2.3.5 analysis. Six measurements per arm (reverse
pairs or all permutations), ratio of mean panel medians and 97.5%
paired percentile intervals from 10,000 whole-seed draws. Synthetic
input creation, common prior training and scoring outside session
time. R868 replay and all three compressed summary checks matched.
Independent adjacency and marginal probability replay checked every
answer against acquired cutoffs. No acquisition-quality gain claimed.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 869 870 871; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  python scripts/check_r$n.py "$D"
done
~~~

For audit alone copy runs.jsonl.gz to an empty directory per study,
then run its checker with assertions enabled. Seeds reconstruct all
inputs. Trials contain ns and output masks, with route or bank-use
count inserted before masks in the routing studies. Offline ns are
training generation and fit, shared across patterns. Mean and range
columns follow runner arms. R870 appends the hindsight minimum to
means. R869 errors count learned-rule mismatches against gold.
