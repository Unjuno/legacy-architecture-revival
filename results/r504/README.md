# R504 · Amortizing the next question

[Plan](../../research/R504.md) 84b818d7 · [runner](../../scripts/r504.py)
a9676784 · [audit](../../scripts/audit_r504.py) a3aeeade ·
[report](report.json) · [tasks](tasks.jsonl) · [runs](runs.jsonl) · [host](meta.json)

**PASS against enumeration, FAIL against exact subset counting.**
One learned question followed by R502 balance reconstruction gained
0.589 pp of group accuracy over either exact splitter (98.75%
paired interval −0.151 to +1.365 pp). Median paired selector speed
ratios were 2.497 (2.261–2.747) versus enumeration and 0.583
(0.568–0.601) versus DP. Selection alone is timed for the gate.

|Question|Winner %|Minimum imbalance hit %|Median selection µs|
|---|---:|---:|---:|
|Uniform random expectation|81.965|10.20|unmeasured|
|Exact enumeration|82.849|100|318.25|
|Exact DP|82.849|100|72.16|
|Closest transitive balance|82.974|61.33|19.60|
|Learned, three fits|83.438|66.47|123.86|

A balanced split need not maximize downstream accuracy. Learned
minus cheap was 0.464 pp (−0.175 to +1.134 pp, exploratory).
Prefer the cheap rule in this Python environment when that uncertainty
is acceptable. DP computes each edge count by summing prefix counts
times suffix counts over valid transitions that place its first node
before its second. It matched every enumerated count on test graphs.

## Scope and cost

Uniform orders, 14 revealed conflicts, eight unary directions. First
representative per unseen sorted multiset of predecessor/successor
count pairs, excluding R502. The independent Boolean matrix audit
checks separation, MLP decisions, every reconstructed program and
all 458752 branch winners. Selection uses edges only. The fixed
balance builder sees one extra truthful comparison. Scores are
absolute fractional split imbalance predicted from balance distance,
comparability and predecessor/successor union sizes, intersection
sizes and absolute size differences. The 16-unit MLP proposes one
question per graph. Its role ends before rule construction.
No generated code, external calls or real language data.

Generation including exclusion took 429 ms. Enumeration for training
labels took 358 ms, features 62 ms and each fit 615–690 ms (fixed
epoch warnings retained). No amortization over DP is supported here.
One pinned Xeon 8573C CPU, unmanaged reported 2300 MHz, Python
3.12.14, NumPy 2.3.5, sklearn 1.8.0 float64. Batch one graph.
Report means give winner accuracy, fractional imbalance and optimal
split frequency. Times give median selection, rebuild and 64-group
service ns, averaging fits within graph first. Random times of zero
mean unmeasured. Quality and speed arrays give estimate then limits.
Exact labels and test responses are never inputs to the test MLP.
A subsequent native check found numerical tie instability in the
learned arm. See [R505](../r505/README.md) and [R506](../r506/README.md).

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python scripts/r504.py /tmp/new504
    python scripts/audit_r504.py /tmp/new504
    python scripts/audit_r504.py results/r504 | cmp - results/r504/report.json
