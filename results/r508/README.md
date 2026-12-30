# R508 · Group size changes the preferred question

**PASS for noninferiority to early priority only.** [Plan](../../research/R508.md)
b1a14427 · [collector](../../scripts/r508.py) and [scalar check](../../scripts/check_r508.py)
c94656df · [counts](counts.jsonl) · [summary](report.json).

|Frozen selector, winner %|2|6 (reference)|16|64|
|---|---:|---:|---:|---:|
|None|89.648|79.325|76.918|80.189|
|Closest balance|91.273|82.351|80.402|83.836|
|Exact count split|91.380|82.422|80.064|83.642|
|Learned split|91.335|82.429|80.140|83.237|
|Early priority|93.490|84.951|79.586|80.591|
|Learned gain|93.522|85.057|79.630|80.577|

Learned gain minus early priority in pp with 98.34% paired intervals
was +0.032 [−0.269, +0.330] for two, +0.044 [−0.428, +0.516]
for sixteen and −0.014 [−0.311, +0.280] for sixty-four. Each lower
bound exceeds −1 pp. However, both methods trail closest balance
at 16 and 64. This reversal is exploratory. Larger groups can
share the same leading attributes among several strong candidates,
making later fields relevant. This mechanism remains a hypothesis.

Use R507's host, dependencies, sign convention and subset formula.
No timing comparison. Exact Python integer counts avoid overflow
for large subsets. One line per R507 test graph, sizes in table
order and columns for no query then 14 branches. Scalar bit sets
reproduced all 30720 counts. The size-six replay matches R507.
Frozen interventions isolate changes to the group distribution.
The same 512 graphs are reused. Next compare a frozen size-based
choice between early and closest balance on fresh graphs against
a selector trained across group sizes.

    python scripts/r508.py /tmp/new508
    python -S scripts/check_r508.py /tmp/new508
    cmp /tmp/new508/report.json results/r508/report.json
