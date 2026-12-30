# R535 · Three reusable questions face an information limit

**PASS for the limitation.** [Plan](../../research/R535.md)
de4979db · [driver](../../scripts/r534.py) ec1608b3 · [blocks](runs.jsonl)
· [summary and host](report.json)

The best shared question tree selected in hindsight for 16 groups
averaged **96.991%** (95% empirical Bernstein interval
96.612–97.370%). Thus **97.370% is an upper confidence endpoint**
for expected performance of any policy acquiring three pair answers
before seeing a group on this synthetic panel. The lower endpoint
only describes the optimistic diagnostic. The separately optimized
group-aware trees averaged 99.913% here, descriptive. See R534 for
the prespecified group-aware test. No joint coverage across studies
is claimed.

## Why this limits a generated structure

Fix a graph, signs and a question policy. Its three adaptive
comparisons define a tree. At every leaf even an unrestricted
decoder can do no better in expectation than selecting a plurality
winner for each group given orders consistent with the answers.
The average of its 16 group scores is unbiased for its population
score. Maximizing over trees after seeing all groups can only
increase this sample average. Taking expectations preserves that
inequality, including for randomized policies independent of the
groups. More sampled groups reduce opportunities to fit incidental
patterns in the sample. Changing group count tightens the diagnostic
and does not change the blind policy's input.

The constraint applies equally to hand-built and generated rules
under the same observations. It does not cover extra knowledge,
additional questions, shifts in the prior or group-conditioned
acquisition. A perfect hidden-order oracle is the reference here.
This does not preclude matching a less accurate trained teacher.

## Controls and costs

With three replies, closest balance scored 89.686%, exact split
89.640% and frozen MLPs averaged 93.987%. Median Python build
times for full response trees were 578, 923 and 1179–1207 µs
respectively. These descriptive controls use a fixed classical
balance decoder. [R534](../r534/README.md) defines timing, schema
and search. No new training or deployment benchmark. Next compare
selecting a final question after seeing the group with using all
three before it. Charge for repeated queries when rules are reused.

    OPENBLAS_NUM_THREADS=1 python scripts/r534.py /tmp/new535 535
    OPENBLAS_NUM_THREADS=1 python scripts/check_r534.py results/r535 535
    OPENBLAS_NUM_THREADS=1 python scripts/replay_r534.py 535

4096 fresh independent blocks, 65536 groups. All eight direct
partition checks, block inequalities and aggregate checks passed.
All emitted control rules and two- and three-reply counts matched
independent permutation replay.
