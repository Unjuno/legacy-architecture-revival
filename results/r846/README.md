# R846–848 | Online collision answers without enumerating completions

[Design](../../research/R846.md) · [Results](summary.json) ·
[Layout design](../../research/R847.md) · [Layout results](../r847/summary.json) ·
[Trace-free design](../../research/R848.md) · [Trace-free results](../r848/summary.json)

The R845 influence planner used fewer observations but its one-session
planning cost dominated at eight erasures. For cheap local reads, run
the Boolean rule directly. Benchmark a bulk read before committing to
conditional retrieval. No generator or external model is required.

## Matched comparisons

Mean task-median µs for five queries. Savings use the eager arm as
denominator. Each study uses fresh tasks. Only eight erasures are primary.

|Study and storage|Missing|Eager|Online|Saving [95%]|
|---|---:|---:|---:|---|
|846 SQLite scalar, all|8|14.46|11.86|18.0% [14.9,21.0]|
|846 SQLite scalar, relevant union|8|16.55|11.86|28.3% [26.2,30.4]|
|846 dictionary, all|8|5.12|5.22|−2.0% [−5.5,1.4]|
|847 packed, traced|8|4.77|4.22|11.4% [10.4,12.5]|
|848 packed, bulk overlay|8|4.50|4.18|7.2% [3.1,12.7]|
|846 SQLite scalar, all|48|60.45|12.79|78.8% [77.6,80.1]|
|847 packed, traced|48|8.16|4.81|41.1% [39.6,42.5]|
|848 packed, bulk overlay|48|6.18|4.64|25.0% [23.0,26.8]|

R846 and R847 **PASS** their 10% gates. R848 **UNCERTAIN** on the
same threshold with a stronger bulk overlay and no trace collection.
Do not attribute cross-panel changes solely to callbacks. The 48-edge
panel also changes type count and query locality.

R846 influence took 2,123 µs including construction on SQLite and
averaged 4.38 reads versus 4.97 online. Influence enumerates 256 worlds
here and was excluded at 48 erasures because its explicit table needs
2^48 entries. R847 packed gating inspected 4.82 logical bytes at eight
erasures yet still fetched the entire BLOB in 99.61% of sessions.
Thus byte savings are not equivalent to database call savings. The
range control fetched separate rows in one statement (6.40 µs).
R848 removed per-byte callbacks in eager and instrumentation in both.

## Scope and correctness

For sorted triples of distinct markers, any positive cross edge between
their types settles the Boolean OR. A repeated type also fires at degree
two. When no cross term fires, those edges contribute zero to that
degree and can be omitted. For each disjunction or degree test compare
known positives and known positives plus remaining unknowns with the
threshold. Stop on a definite answer and share fetched bits across the
five queries. This is exact for the synthetic monotone R841 grammar,
without a claim of optimal read order. Runtime copies the input array
and scans at most the relevant lists per query. The shared grammar
stores all triples and incident lists. No original-language inference,
proposal enumeration, teacher comparison, power or peak RAM claim.

R845 primary summary replayed. Independent adjacency sets verified all
recorded outputs. R846 additionally replayed 512 × 256 small completions.
Each panel used 16 seed blocks, 32 tasks per size per block, three shuffled
timings each. Common task generation and masking are outside session
time. R846 grammar setup for both sizes took 1.95 ms. Source preparation
is recorded separately in meta.json per panel (R848 packed population
9.85 ms for 1,024 sessions). Reuse of these sources is assumed. In-memory
SQLite, no network. Next compare directly compiled bit-mask predicates
with bulk evaluation under the same packed layout and query count.

## Reproduce

Runners e695d8bf, 20ab27be and 480de4cb respectively. Linux AMD EPYC
9V74, uncontrolled clock, CPU 2, CPython 3.12.14 integer/Boolean,
SQLite 3.53.1, NumPy 2.3.5 for analysis. JSONL records full evaluation
world, hidden positions, triples and each trial's ns and hit mask.
R846–847 include logical read paths. Summary ns ranges are minimum,
median and maximum task medians. R847 means include logical and SQL
read counts after time. R848 arrays order eager then gate.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 846 847 848; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  if [ "$n" != 848 ]; then python scripts/check_r$n.py "$D"; fi
done
~~~

For replay copy each runs.jsonl to a separate fresh directory. Run its
checker with assertions enabled, using python scripts/r848.py "$D" check
for the last study. All three summaries reproduced byte for byte.
