# R260 · Early refresh fails on fresh unfiltered tasks

[Protocol bcf36c0](../../research/R260.md) · [raw](runs.jsonl) ·
[summary](summary.json) · [environment](meta.json)

**H06 FAIL for the registered 0.5 pp benefit. Construction cost FAIL.**
Keep late refresh for this distribution. No inference that the small
negative point estimate establishes accuracy harm. H1–H3 NOT_RUN.

|52 noisy answers|Uniform accuracy|Exact /192|Build ms|With setup /192 ms|With full setup ms|
|---|---:|---:|---:|---:|---:|
|Late only|99.6782%|180|24.129|29.090|976.636|
|Early plus late|99.6724%|179|31.251|36.211|983.757|

Early minus late was −0.0058 pp (97.5% paired interval −0.1331 to
+0.1099). The time ratio was 1.245 (1.186–1.301). The registered
threshold inherited from the disputed cohort exceeded the 0.322 pp
headroom observed here. We retain the decision and flag the ceiling.
Even choosing the more accurate of these two tables with perfect
hindsight on each task would add only 0.03664 pp on this sample.
This post hoc bound applies only to selection between these outputs.

80 traces changed, 61 final ranked lists changed including scores,
and six emitted tables changed. Four accuracy gains, two losses and
186 ties included a loss of 8.147 pp on 26001038 and gain of 7.026 pp
on 26001055. Only the former changed exact recovery. The other two
seed blocks showed less than 0.000001 pp mean change each. R257 used
selected disputed cases. Here all tasks receive the two four-question
extensions before the intervention. Comparing across studies cannot
isolate the effect of selection alone.

## Scope and reproduction

Run `bash scripts/replay_r260.sh /tmp/new-r260`. GCC -O3 AVX2 POPCNT,
integer ranking, Python and NumPy, one pinned CPU, uncontrolled clock,
one task per build. Each ns array records initial acquisition through
48 answers, pool selection, four probes, final ranking, compilation
and validation (shape, membership and simulated answer replay).
The pool stage alone grew from 0.154 to 7.051 ms. Final ranking still
cost 12.611 and 12.829 ms respectively. No cutoff fallback fired.
Setup figures allocate one measured 952.507 ms library/index load.
They exclude process launch, source compilation, synthetic target
sampling and research checks. Peak RSS covers both arms and audits
together. No serving speed, energy or separate peak comparison.

Every pair matched through 48 answers. Separate audits replayed
compilation for all outputs and exhaustive catalogue ranking on 12
pairs. The analysis checks all 384 traces, final candidate errors,
priority losses and exact integer agreement counts over all binary
strings of length 70. Exact recovery compares canonical minimal tables.
Five-state topologies are excluded using the R249 chain and R249
itself. These are synthetic results on one host.

Next test whether the final 3,705,306-candidate scan earns its cost
against reranking the existing 1024 after identical observations.
Register a noninferiority margin on fresh tasks before measuring.
