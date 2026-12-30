# R507 · Learn downstream winner agreement directly

**FAIL for the joint advantage.** Changing the training target helped
the MLP. An inexpensive classical priority rule recovered most of
the gain without fitting. [Plan](../../research/R507.md) 5689a5ba ·
[collection](../../scripts/r507.py) 8d1f8580 · [audit](../../scripts/audit_r507.py)
cb947686 · [training labels](labels.json) · [test branches](runs.jsonl)
· [report](report.json) · [environment and training](meta.json)

|One extra question|Winner accuracy %|Median selection µs|
|---|---:|---:|
|None|79.325|—|
|Closest transitive balance|82.351|27.53|
|Exact count split|82.422|97.24|
|Learned split|82.429|46.50–48.19|
|Early priority|84.951|28.25|
|Learned downstream gain|85.057|46.54–47.90|
|Best question given hidden order|94.964|—|

Learned gain minus learned split was +2.628 pp (97.5% paired
interval +1.869 to +3.387). Against early priority it was +0.106 pp
(−0.359 to +0.566). The latter upper limit misses the required 1 pp.
Intervals resample graphs after averaging the three fits. They do
not cover independent training sets. The hidden-order row is diagnostic.

## What changed

Reuse the 1024 R504 training graphs, features, 16-unit MLP, optimizer
and seeds. Freeze R504 split weights as a comparison. Both networks
use the R506 rounding convention. Fit ten times the change in
common-winner probability after each possible truthful demonstration.
This is offline supervised regression. At test time all selectors
receive only the directed edges. The early control considers
incomparable pairs first, minimizing the later of their two balance
scores (ancestors minus descendants), then the absolute gap and
field IDs. Each method asks one question and uses the same R502
balance builder. The resulting eight-byte signed rule runs alone.

For two strict rankings and candidate v, let b(v) be the number of
other candidates below v in both. For integer group size k from 1
to 256, the number of unordered groups with a common winner is the
sum over v of choose(b(v), k−1), taking impossible choices as zero.
The remaining k−1 candidates must all lie below the unique winner.
Divide by choose(256,k) for uniform sampling without replacement.
Counts are dimensionless integers. The collector counts inversions
in rank order and the independent audit intersects lower sets.
The primary outcome uses k=6 over all groups on 512 fresh graph
signatures. A separate 64 sampled groups per graph gives per-fit
changes relative to no question (gains, losses, unchanged). Early
priority fixed 2498 and broke 740 of 32768. Learned gain fixed
2498–2561 and broke 685–742. Oracle picks use the population score.
Winner arrays store positions within each group, first truth,
then no intervention and the 14 branches in missing-pair order.

## Costs and limits

On Xeon 8573C CPU 0, reported 2300 MHz unmanaged, single-thread
NumPy float64, exact integer labels, batch one graph. Labeling took
6.311 s, training features 0.049 s, each fit 0.676–0.713 s. Test
generation took 0.459 s. Fixed 40-epoch warnings retained. Timings
are single observations per graph, shuffled arms, fit-specific medians.
The table excludes response latency, rebuild and serving. Early
priority wins on observed selection cost even before training.
No native speed inference. The old split weights use the original
training task files. New test signatures exclude R502 and R504.
Clean synthetic data, no human or language measurement. See
[R508](../r508/README.md) before generalizing to larger groups.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python scripts/r507.py /tmp/new507
    python scripts/audit_r507.py /tmp/new507
    python scripts/audit_r507.py results/r507 | cmp - results/r507/report.json
