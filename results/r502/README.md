# R502 · Unseen priority rules from partial demonstrations

[Registration](../../research/R502.md) 4ec2ebfb · [builder](../../scripts/r502.py)
88b86bf7 · [independent audit](../../scripts/audit_r502.py) f45e5243 ·
[report](report.json) · [tasks](tasks.jsonl) · [runs](runs.jsonl) · [host and fits](meta.json)

**FAIL for a 2 pp direct advantage. H08 PASS for observed consistency
only.** On 64 held-out sign families × four permutations, direct
minus transitive balance was +0.233 pp on the missing pairs (97.5%
family bootstrap −0.437 to +0.865 pp). All 768 learned outputs
satisfy the observations. The resulting 100–100% bootstrap is
degenerate and cannot bound failure on new distributions.

|Builder|Missing pairs %|Consistent %|Exact order %|Group winner %|
|---|---:|---:|---:|---:|
|Random order|49.97|0|0|37.60|
|Raw edge balance|78.40|43.75|1.17|76.59|
|Transitive balance|81.75|100|6.64|83.47|
|Mean feasible rank|82.03|100|6.64|84.06|
|MLP direct|81.98|100|6.64|84.05|
|MLP plus constrained sort|81.98|100|6.64|84.05|
|Target injection|100|100|100|100|

The 14 observed conflicts left 2–278 feasible orders, median 28.
No task was uniquely identified. Direction signs come from eight
unary observations. The time-independent executable stores one byte
per field in priority order (double its zero-based index plus one
for positive direction). Every order has the same length and uses
the same classical tuple comparison, with zero downstream model
calls. Observed consistency does not imply functional recovery.
Swapping any two priorities changes at least one conflict answer.

This extends the [R470](../r470/README.md) inverse agenda mechanics
using its priority function. It does not change Norvig's actual
three-field reference policy. Both existing agenda verifier commands
passed before collection. The MLP predicts normalized rank from
direct and transitive predecessor/successor counts and sums of
successor counts on each side. One score pass and stable sorting
emit the order. Restricting each choice to topologically available
fields changed zero test payloads. No extra search or refit in
direct mode. Removing transitive information from the classical
balance rule lost 7.88 pp downstream. Relative to transitive balance
the direct route gained 254, lost 183 and preserved 11851 winners
across three fits. Use report.json. The retained initial.json
incorrectly compared seed-averaged binary outcomes to ±1 for pooled
transition counts. The revised audit pools individual changes.
Primary estimates are unchanged.

## Costs and limits

Single CPU 0, Xeon 8573C, 2300 MHz reported unmanaged, Python 3.12.14,
NumPy 2.3.5 and sklearn 1.8.0 float64. Generation across splits
137 ms, training feature assembly 128 ms and fits 1.26–1.61 s each.
Fixed 50-epoch limit warnings and loss traces are retained. Model
archives contain the two coefficient arrays then two biases.
Single-task construction including constraint check and encoding
took median 16.5 µs for transitive balance, 124.0 µs for feasible
mean and 142.6–148.0 µs for direct by seed. These observations
include Python dispatch. H09 remains exploratory with no observed
savings over balance, even before training. No equal-cost claim,
power or RAM measurement. Report means follow the four table
metrics as fractions. Times are median construction and 16-group
service ns (zero construction denotes unmeasured diagnostics).
Aggregate times average fits per task before taking the median.
Transitions list gains, losses and unchanged relative to balance.

The sign word in priority order is invariant to field renaming.
Signs are copied from clean unary observations. The neural scorer
never sees them, so this split permits repeated unsigned graph
patterns. It tests held-out signed rules, not novel graph motifs.
The task distribution is synthetic. H1/H2/H3 for semantic learning
remain open. See [R503](../r503/README.md) for a supply intervention.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python -S scripts/verify_faustus_agenda.py
    python -S scripts/verify_faustus_agenda_wiring.py
    python scripts/r502.py /tmp/new502
    python scripts/audit_r502.py /tmp/new502
    python scripts/audit_r502.py results/r502 | cmp - results/r502/report.json
