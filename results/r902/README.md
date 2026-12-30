# R902–903 | Does the latent family need to be learned?

[Shift protocol](../../research/R902.md) · [Attribution protocol](../../research/R903.md) · [Fresh records](../r903/) · [R901 baseline](../r900/README.md)

## R902 | Accuracy on repeated triples (%)

|Family|Midpoint|R901 fixed|Equal families|EM|Oracle|Fixed minus EM, pp|
|---|---:|---:|---:|---:|---:|---|
|Single|97.512|99.437|99.416|99.440|99.443|−0.004 [−0.042, 0.032] PASS|
|Skew single|98.353|99.488|99.499|99.478|99.489|+0.010 [−0.047, 0.067] PASS|
|Pair|97.481|98.437|98.650|98.644|98.681|−0.207 [−0.318, −0.103] FAIL|
|Skew pair|97.900|98.645|98.778|98.749|98.782|−0.104 [−0.220, 0.015] UNCERTAIN|

The simple .5 single-center prior missed the −0.10 pp margin on
uniform pairs, narrowly by the upper interval endpoint. Both copy
probability and supported structures changed against EM. This result
alone cannot identify a learning benefit. The oracle receives the
population mixture for diagnostics and can lose on a finite sample.

Each synthetic task has one or two distinct shared cutoffs. Each type
copies a uniformly chosen center with probability .8 and otherwise
draws uniformly from 1..6. Skew assigns 80% inclusion probability to
cutoff 1, uniform within each stratum. Training and test are matched
by family, with seven vs twelve types. Family shift here challenges
an assumed prior, not adaptation to hidden drift after training.

The dictionary enumerates six singles and fifteen pairs. Equal families
puts half the mass on each family, uniform within it. EM starts there
and iterates 20 times on 128 training tasks, adding one pseudocount
distributed like the initial weights. Training sees gold cutoffs and
no center labels. At inference multiply each component weight by the
likelihood of the observed probes, then mix conditional cutoff CDFs.
Use the first degree reaching half mass, with a relative tie tolerance
of 1e-12. Only the diagnostic uses actual family weights. The three
dictionary arms know .8 by construction.

R902 mean panel times in table order were 159.51, 213.17, 252.58,
253.16 and 251.92 µs. The equal dictionary cost about 18.5% more than
R901 fixed. Median training data generation and EM fitting took 2.980
and 0.386 ms. One-time grammar plus simple table setup took 0.648 ms,
additional dictionary setup 0.686 ms. Setup excludes module import and
construction of module constants.

## R903 | Change only the prior weights

Fresh uniform pair tasks, .8 copy probability and identical dictionary
kernel. Giving pairs zero mass achieved 98.619%, equal families 98.755%
and EM 98.760%. Equal minus single-only was +0.136 pp [0.072, 0.202],
**UNCERTAIN** against +0.10. Equal minus EM was −0.006 pp
[−0.066, 0.050], **PASS** against −0.10. Thus the untrained mixture
sufficed relative to EM at this tolerance. The zero-mass control still
computes all 21 components, isolating accuracy rather than pricing an
optimized single-only implementation. R901 fixed scored 98.652% on
these panels, a smaller descriptive deficit vs EM than in R902.

R903 mean panel times for midpoint, R901 fixed, equal, EM and
single-only were 166.60, 228.41, 264.69, 264.34 and 266.38 µs.
Median data generation and EM fitting were 3.150 and 0.403 ms.
One-time simple and additional dictionary setup were 0.278 and
0.148 ms. Use the fixed dictionary when pair coverage matters and
the extra runtime is acceptable. Retain the smaller prior for
single-center workloads. Next vary the copy probability independently
of dictionary support to test dependence on privileged knowledge.

## Reproduction

Runners b2d3746f and b76cc35d. Linux AMD EPYC 9V74 CPU 2 uncontrolled
clock, CPython 3.12.14, NumPy 2.3.5, float64 and integer masks, single
BLAS thread. Per study 24 seed blocks, four families, eight panels
each, 16 graphs per panel sharing 175 triples. Accuracy averages
seeds. Intervals use 10k paired seed draws, 98.75% in R902 and 97.5%
in R903. Timings average panel medians across five shuffled trials,
including encoding, query bank, inference and answer masks on resident
inputs. Training metadata stores seed, family, generation and fit ns,
and component weights. Summary counts start with repeated queries
then errors in arm order. Replay refits EM, checks leave-one-out
marginals and independently evaluates pairwise answers. Both compressed
replays matched byte for byte. No teacher, peak memory or real data test.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in 902 903; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
  N=$(mktemp -d)
  taskset -c 2 python scripts/r$i.py "$N"
  python scripts/check_r$i.py "$N"
done
```
