# R589–591 · Degree, incremental maintenance and repeated marker visits

[Previous replacement contract](../r587/README.md) and protocols
[R589](../../research/R589.md), [R590](../../research/R590.md),
[R591](../../research/R591.md). Norvig (1989), DOI
10.1207/s15516709cog1304_4, Tables 2–3, Figure 8 and §8.2,
pp. 599–601. R588 replay passed 8,192 batches before R589.
Only repository marker mechanics on synthetic typed graphs are
evaluated. No KODIAK acceptance, external language understanding,
historical causation or teacher comparison is inferred.

Eight vertices, three marker origins and 16 batches. Each of
15 edit boundaries chooses four sources. Replace one slot in
every eight per chosen source. This changes 1/16 of all links
at each degree. Lower degrees use prefixes of the same initial
adjacency and update sequence, with identical marker batches.
Loops and parallel edges are allowed. Degree is outgoing slot
count, not distinct neighbors. Reachable states and proposal
volume also change. These are not isolated estimates of the
cost of shifting a list.

## R589 · UNCERTAIN

Mean of per-graph median total ms, including conversion, cache
build, all updates, ordered witness paths and proposal records.
64 graphs per row. Three cold randomized rounds each.

|Degree|Stock|Delayed rebuild|Sorted patch|Rank masks|Mean proposals per batch|
|---|---:|---:|---:|---:|---:|
|8|0.436|0.457|0.392|0.397|0.36|
|32|9.073|4.064|3.897|4.091|96.91|
|64|23.318|8.763|7.654|7.788|213.85|

Sorted patching had the lowest point estimate at each tested
degree. No simultaneous interval established a 10% saving
over delayed rebuilding. At 64 the margin was 0.233 ms
[−1.514, 1.980]. Explicit edits took 0.498 ms vs 0.149 ms
for delayed, which charges reconstruction during later searches.
Mean maximum retained index containers were 44,739 vs 32,126
bytes respectively. No crossover is established.

## R590 · UNCERTAIN

[Measurements](../r590/report.json). Keep sorted patches fixed.
In the stock traversal of this index, a duplicate marker, vertex
and state triple is discarded when removed from the FIFO.
Reserving it at first insertion is equivalent because later
copies cannot precede the first, never expand and carry no
additional output under this first-witness contract. This
argument would fail if multiple witness paths were required.
The split control uses distinct per-marker sets of vertex-state
pairs. The default remains late reservation.

|Degree|Late ms|Early ms|Split ms|Insertions late → early|Peak queue late → early|
|---|---:|---:|---:|---:|---:|
|8|0.466|0.442|0.460|11.45 → 10.62|4.35 → 4.09|
|32|4.611|4.366|4.265|262.34 → 111.53|94.25 → 42.32|
|64|8.814|7.512|7.647|766.15 → 165.81|363.58 → 82.28|

Queue columns are per-batch means measured separately. At 64,
insertions fell 78.4% but the 10% total time margin was 0.420 ms
[−0.154, 0.994]. Work to visit outgoing links and emit collisions
remains. All degree-specific intervals included zero. These
results motivated a separate single-degree replication.

## R591 · PASS at degree 64

[Confirmation](../r591/report.json). Fresh 96 graphs, 24
seed streams of four graphs, five randomized cold rounds.
Mean typical total fell from 8.105 to 6.950 ms (14.3%).
The 10% margin was 0.345 ms [0.117, 0.572] at 95%.
Average insertions fell from 754.31 to 164.95 per batch and
mean peak waiting entries from 357.25 to 82. Index container
estimates were identical at 44,137 bytes. Queue counts are
not process RAM. For this dense fixed-slot workload use
`bind_replacements(graph, reservation="early")` from
[transition_cache.py](../../experiments/faustus_minimal/transition_cache.py).
Keep calling the returned function's replace method on slot
changes. There is no new default or inference model. Next
test variable vertex count and lower reconvergence at the
same degree before generalizing this recommendation.

## Audit and reproduction

Paired seed means, t intervals. R589 and R590 each use eight
streams of eight graphs per degree and Bonferroni correction
across the three tested degrees for 95% family coverage. R591
has one preregistered degree. Python 3.12.14, NumPy 2.3.5,
SciPy 1.17.0, pinned CPU, one graph per timing. See meta.json
for hardware snapshot and revision. Use fresh paths.

Each runs.jsonl row identifies deterministic input via
r589.tape(seed, j, degree), and records batch counts, index
samples and all total, initialization and explicit edit timings
in ns. Report ns ranges contain min, median and max total.
The R587 container accounting excludes scratch, output and
shared objects. queue.jsonl stores insertions including origins
and peak waiting entries for each batch from untimed replay.
Independent R1 regex and collision set checks accompany exact
ordered witness and proposal comparisons to stock across 3,072,
3,072 and 1,536 batches respectively. Focused tests include
multiple markers sharing a vertex, duplicated links, cycles
and first-witness changes after editing. An initial fixture
import error was corrected before running those tests.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/test_r586.py
python scripts/test_r587.py
python scripts/test_r590.py
python scripts/r589.py /tmp/new589
python scripts/check_r589.py /tmp/new589
for n in 590 591; do
  python scripts/r$n.py /tmp/new$n
  python scripts/r$n.py /tmp/new$n check
done
```
