# R564–566 · Reuse under chain renaming

[Previous task](../r562/README.md) and protocols
[R564](../../research/R564.md), [R565](../../research/R565.md),
[R566](../../research/R566.md). Each run has 512 fresh groups
from four streams and all 90 possible orders per group. The unit
of cost is one tree construction and 90 executions plus one
ten-thousandth of the relevant offline preparation. This assumes
10,000 new groups per library, with orders varying between uses.
The simulator supplies truthful pair responses. No model calls.

## R564 · PASS

Permuting three chains preserves within-chain order and bijects
the uniform worlds. Select the smallest first-occurrence partition
key across six permutations. Invert the selected mapping at each
query and swap children for reversed pair IDs. Relabel leaves by
the current winners. This preserves path lengths and optimality.
On a miss build a fresh entropy tree. Canonicalization reduced
244 templates to 148 and increased hits from 343 to 420. All
77 extra hits needed questions. Calls improved on 27 tasks, tied
on 485. Mean online cost went from 824 to 742 μs. Amortized
cost went from 1,148 to 958 μs. Paired 5% margin 133 μs
[95, 172]. Offline preparation took 3.248 vs 2.163 s.

## R565 · PASS

Precompute a bit per ordered word pair and world. A word wins
exactly where its seven pair masks intersect. All 368,640 bits
checked against tuple comparison. This table is specific to
six bits, and enumerating words and worlds limits scale.
[Summary](../r565/report.json). Mean amortized μs were 566
for packed uncached entropy, 441 for packed canonical optimum
and 941 for scalar canonical optimum. The latter two emitted
identical trees. Paired 5% margin vs packed entropy 96 μs
[66, 125]. Both packed arms pay the same 35.6 ms table build.
The cached method improved comparisons on 71 tasks without loss.
This comparison confounds cache reuse with optimal synthesis.

## R566 · FAIL

[Matched cache summary](../r566/report.json). Both libraries
hit 424 groups. Optimal trees improved 56 and tied 456.
The greedy cache took 0.178 s offline, optimal 2.001 s.
Both include the same 29.2 ms table cost. JSON libraries occupy
31,606 and 31,419 bytes excluding the shared masks and runtime.

|Method|Mean questions per decision|Local amortized μs per group|Modeled ms per group at 1 ms per answer|
|---|---:|---:|---:|
|Uncached entropy|1.533|561|138.526|
|Canonical greedy|1.533|265|138.230|
|Canonical optimal|1.509|427|136.210|

The 5% margin versus cached greedy was −4.891 ms
[−5.521, −4.262] with modeled delay. At zero delay it was
−175 μs [−188, −162]. Greedy is preferable locally at this
volume. The 161.51 μs local cost difference divided by
90 × (1.53294 − 1.50870) saved calls yields about 74 μs
per answer for mean cost parity. This is a point estimate,
not a measured service latency. At 1 ms the estimated savings
are only 1.46%. Next test a partial library under lower reuse
rates and larger domains before paying for exhaustive partitions.

## Audit and reproduction

From repository root, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0,
sklearn 1.8.0. Use fresh output paths. R565–566 audits reference
the archived R564 canonical library. See each meta.json for CPU,
clock snapshot, revision and offline costs. Pinned single CPU,
one randomized pass per group, integer masks, batch one.
Timing arrays give min, median, max and mean ns. Intervals use
paired task t estimates conditional on a single offline timing
and training library. Shared world enumeration, warm subset
caches, instrumentation outside builders, file IO, maintenance
and independent audits are excluded. Energy and peak RAM
unmeasured. No teacher speed or general semantics conclusion.

```sh
export OPENBLAS_NUM_THREADS=1
for n in 564 565 566; do
  python scripts/r$n.py /tmp/new$n
  python scripts/check_r$n.py /tmp/new$n
done
```
