# R584 · Reuse FAUSTUS marker transitions

[Protocol](../../research/R584.md) and [source scope](../../research/FAUSTUS_IMPLEMENTATION_EVIDENCE_MATRIX.md).
Norvig (1989), DOI 10.1207/s15516709cog1304_4, Tables 2–3
and Figure 8, pp. 599–601. This synthetic mechanics test
transfers the reuse question to the existing partial recognizer.
It measures no natural language accuracy or agenda acceptance.

Bind the successor list to one immutable typed graph, keyed by
concept and DFA state. Never reuse the visited set or witness
paths across queries. Preserve edge order and parallel entries.
Rebind after graph changes. The plain arm uses the new loop
without caching. Stock includes its existing statistics counters.
The eager arm indexes every state at every source vertex.
Times include conversion from edge lists, indexing, marker
propagation and full collision proposal materialization.

|Graph and batches|Stock μs|Plain μs|Lazy μs|Eager μs|
|---|---:|---:|---:|---:|
|Sparse 1|12.6|11.8|12.4|63.5|
|Sparse 32|230.8|242.4|188.1|249.7|
|Dense 1|218.9|279.3|221.6|372.9|
|Dense 32|7023.4|8732.9|4046.0|3521.1|

**PASS** for lazy at 32 dense batches. The 10% margin was
2.275 ms [1.636, 2.915], paired seed t 95%. The 42.4%
reduction vs stock is specific to this repeated static workload.
Eager was fastest there descriptively, but had the highest
one-batch cost. No timing gate for secondary arms. Next test
graph edits and explicit invalidation with memory accounting
before recommending a default. No generator or semantic teacher
was used. H1/H2/H3 and historical causes remain open.

Eight seeds, 16 paired fixtures each, three cold rounds in
random method order. Reported times average per-graph medians.
The one-batch timing is the first checkpoint of 32. Dense
graphs have eight times as many edges with labels sampled
from the paired graph. Inputs regenerate from seed, index
and density via scripts/r584.py. Each row retains round-level
ns and accepted/proposal counts per batch. Ranges give minimum,
median and maximum. Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0,
pinned CPU in meta.json. No graph acquisition, RAM or power
measurement. Existing defaults unchanged.

The R1 minimal verifier passed. The historical archive extraction
was interrupted during a missing-object fetch. Its frozen verifier
requires the original registered commit, so no archive identity
claim is made. The checker regenerated all 1,200 original fixtures
from their seeds with the current generator. These and 8,192 new
batches agreed with the independent regular-language and collision
set checks. Ordered witnesses and proposal records were separately
compared to stock. A shared transcription error remains possible.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/verify_faustus_minimal.py
python scripts/r584.py /tmp/new584
python scripts/check_r584.py /tmp/new584
```
