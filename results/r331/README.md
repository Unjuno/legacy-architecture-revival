# R331 · A fixed-bank limit on exact recovery

[Protocol](../../research/R331.md) · [Tasks](tasks.jsonl) ·
[Summary](summary.json) · [Bounds](bounds.json) · [Host](meta.json)

Run `bash scripts/replay_r331.sh /tmp/new-r331` with R327 retry
artifacts and R152 panel. Join by key to positions 256–447 of
each R327 block. These synthetic tasks were previously studied
but disjoint from R329 and R330. Freeze each R330 B beam of 32
canonical graphs built from the same 48 noisy observations.

## What can a final selector achieve?

Every target is minimal with five reachable states. Any equivalent
five-state DFA must therefore be minimal and isomorphic to it.
Breadth-first discovery in fixed symbol order fixes state numbering.
Consequently the exact target edge tuple must be in the beam.
Conversely, given those edges and the true mask, the target can be
reproduced. The post hoc oracle count is thus tight on this sample.

Allowed output | Oracle exact /576
---|---:
Any mask on a retained graph | 303
Fixed majority mask, rejection on ties | 296
Same mask and minimum observation loss | 276

Archived R327 indexed C recovered **322** languages on these keys,
including 116 absent from the beams. Even perfect selection with
arbitrary masks falls short by 19. This bound applies to exact
language recovery on these banks only. It does not bound word
accuracy or search with different pruning, widths or graph repair.

## Operational comparisons

B retains majority order. E sums likelihoods across all 32 masks.
M sums only over minimal machines. With integer error count e in
0–48 and independent 5% flips, the likelihood equals
19^(48−e) / 20^48. The common denominator cancels. Python integers
preserve exact ties. E and M select the highest weight eligible
mask on the winning graph. M never needed fallback.

Arm | Word % | Exact | Missing | Strict loss | Tie loss | Mask error | Mean ms
---|---:|---:|---:|---:|---:|---:|---:
B | 89.29 | 209 | 273 | 20 | 68 | 6 | 11.47
E | 89.61 | 213 | 273 | 80 | 4 | 6 | 12.51
M | 89.14 | 213 | 273 | 81 | 3 | 6 | 13.19

H06 local UNCERTAIN. E gained 20 and lost 16 versus B (+0.69
points). Fewer ties coincided with many more strict losses.
H02 local UNCERTAIN. M gained five and lost five versus E.
Intervals are discrete with few discordances. Neither improvement
cleared two points across all blocks. Prefer B among these beams
when latency matters. Prioritize coverage before further reranking.
Next vary beam width on new topology-disjoint tasks, accounting
for expansions and time against the indexed control.

One pinned CPU, unmanaged clock, NumPy and Python integer scoring,
batch one, shuffled order, one measurement per arm. Raw ns. Charge
archived observation time, shared B construction, additional
selection, format checks and 128 scalar predictions per arm.
Imports, I/O, evaluation, energy and peak memory excluded. No
generator calls or fitting. Independent scalar endpoint counts
and partition refinement checked 589824 mask scores, 1728 language
products and 221184 predictions. The beam constructor was shared
with R330. H1–3 and real-data transfer remain untested here.
