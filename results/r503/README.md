# R503 · Supply one more comparison

**UNCERTAIN** for the registered 1 pp advantage. [Plan](../../research/R503.md)
2463566a · [collector](../../scripts/r503.py) and [audit](../../scripts/audit_r503.py)
a581a2ca · [branches](branches.jsonl) · [report](report.json) · [host](meta.json)

|Observation policy|Mean feasible orders|Exact order %|Winner %|
|---|---:|---:|---:|
|R502 transitive balance|44.80|6.64|83.47|
|One random unseen pair|31.82|8.01|85.36|
|One closest to even split|22.36|10.55|87.01|

The chosen question improved winner accuracy by 1.653 pp over
uniform random (paired family 95% interval 0.588–2.689 pp).
Relative to no addition it fixed 221 and broke 76 of 4096 winners.
On the same remaining 13 pairs the change was only 84.255% to
84.345%. Random branches went from 81.752% to 82.714%. These
residual pair sets differ between methods. Use common downstream
groups for the primary contrast. Information gain and downstream
utility need not track each other.

All 3584 branches use a clean synthetic answer and the same balance
builder. The selector enumerates the feasible orders before seeing
the answer. Selection alone took median 178.2 µs. It scales poorly
with field count and excludes the cost of acquiring the answer.
Same software, CPU and precision as R502. Reused test families make
this exploratory. No claim that this is cheaper than learning.
Next test selection from local counts on independent graph families.

Report rows are selected and uniform branch average. Columns are
remaining count, exact fraction, missing-pair fractions before and
after, winner fractions before and after, mean gains and losses
per task. The audit independently counts extensions via subset
recursion and replays each winner using integer positional weights.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python scripts/r503.py /tmp/new503
    python scripts/audit_r503.py /tmp/new503
    python scripts/audit_r503.py results/r503 | cmp - results/r503/report.json
