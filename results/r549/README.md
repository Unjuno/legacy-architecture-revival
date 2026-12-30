# R549 · Proposal diversity and selection

**FAIL for a one-point learned advantage.** [Plan](../../research/R549.md)
68f72be0 · [code](../../scripts/r549.py) b48b2485 · [costs](build.json)
· [service](meta.json) · [report](report.json)

|Proposal source|Original seven %|First seven distinct %|Moment selection %|Distinct proposals per leaf|
|---|---:|---:|---:|---:|
|Constrained learned ranks|97.529|97.940|98.327|13.87|
|Exact subset-count sampling|97.740|97.711|98.624|19.19|
|Random available nodes|95.533|96.862|98.113|13.07|

The paired learned minus DP difference after moment selection
was −0.297 pp (95% interval −0.417 to −0.177). R544 enumeration
plus selection scored 98.651%. The small observed DP gap to that
reference is descriptive. No equivalence test was registered.
All policies share the same native consumer and prefix. The
observations support keeping the DP control in future experiments.

On the same DP pool, replacing the first seven with moment
selection added 0.912 pp. For the learned pool it added 0.387 pp.
This isolates selection under the same proposal cap. Across
sources the number of distinct proposals differs. Higher diversity
is a possible explanation, not an identified causal effect.

## Cost and scope

Fresh task seeds 54911–14. Use [R548 conventions](../r548/README.md)
and its frozen MLPs, training set, original tables and simulated
answer source. The exact control draws without replacement up to
the number of feasible orders. Learned proposals use four independent
sets of field-wise slot permutations of the same predicted ranks.
Kahn draws with replacement. Each arm removes duplicates in first
occurrence order, then emits both controls. The moment selector
uses only its sorted pool to estimate R541 first and second moments.
It cannot inspect the full population. Per-leaf JSON arrays add a
fourth entry for distinct pool size to the three R548 fields.
Here the second field is retained rows after selection.

Median Python construction time for both outputs per 512 graphs
was 1.809 s learned, 1.322 s DP and 1.920 s Kahn, including
0.345, 0.394 and 0.521 s for selection. The learned path includes
weight loading. Fitting and R537 calibration remain separate.
Moment service medians across three tables were 3516, 3261 and
3435 ns per eight-request task, respectively. These single-job
measurements do not establish service speed differences. No claim
of overall cost reduction versus enumerating at eight fields.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    g++ -O3 -std=c++17 -Wall -Wextra -Werror -mavx512f -mavx512bw -mavx512vl -DR548 -DBUCKET scripts/r539.cpp -o /tmp/b548
    python scripts/r549.py /tmp/new549 /tmp/b548
    python scripts/check_r548.py /tmp/new549

The first audit invocation looked for a local train.json and failed
before checking the results. The checker now reads the frozen
R548 training archive. No model or measurement was changed.
Next test where subset counting becomes expensive by increasing
field count while retaining a separately checkable reference.

The corrected audit passed on all 28 tables. All emitted orders
satisfied observed precedence and sign constraints, all request
bytes matched independent histogram replay, and aggregates matched.
