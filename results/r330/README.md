# R330 · Noise-aware scores preserve more target graphs

[Registration](../../research/R330.md) · [Raw](tasks.jsonl) ·
[Intervals](summary.json) · [Unresolved counts](paths.json) · [Host](meta.json)

Run `bash scripts/replay_r330.sh /tmp/new-r330` with R327 retry
arrays and logs and R152 panel. Join by key to offsets 128–255
in each 448-task block. Synthetic replay disjoint from R329,
previously scored by R327. Same 48 answers, 128 length-70 tests
and ten width-32 frontiers. C and H count majority contradictions.
B and G marginalize acceptance with a fair prior and assign each
unresolved answer probability 0.5 through depth nine. For example,
two positive answers reaching one state have probability
(0.95² + 0.05²)/2 = 0.4525 versus 0.25 when unresolved.
H and G use R328 learned tie breaking. C and B use random ties.
All use majority loss and fitted masks at completion.

Arm | Word % | Graph retained | Chosen | Exact /384 | Expansions | Local ms | Charged ms
---|---:|---:|---:|---:|---:|---:|---:
C | 82.10 | 71 | 59 | 58 | 975.1 | 11.19 | 11.19
H | 80.82 | 66 | 52 | 52 | 985.8 | 13.05 | 46.11
B | 89.78 | 210 | 140 | 137 | 879.3 | 11.35 | 11.35
G | 89.53 | 206 | 142 | 138 | 879.6 | 13.37 | 46.44

H02 local UNCERTAIN. B gained 7.68 word points over C. The paired
99% intervals were [5.98,13.53], [4.36,12.16] and [1.39,8.75]
points. Only two cleared the two-point margin. H10 UNCERTAIN.
G lost 0.25 points versus B. H09 FAIL. All three lower charged
time ratio bounds exceeded 3.8. Prefer B among these beams.
Indexed R327 C still reached 92.80% and 208 exact recoveries
on these keys. R327 greedy P reached 59.82% and zero.

Post hoc at depth nine B retained candidates with 11.28 unresolved
answers on average versus 31.47 for C. The ranking changes several
factors jointly, so these counts alone cannot identify a cause.
B lost 174 graphs during pruning, another 70 during final selection
and three through mask errors. Next freeze B's final candidates
and test whether marginal likelihood improves selection over
majority loss on held-out blocks. Distinguish missing candidates
from ranking errors.

One pinned CPU, unmanaged clock, batch one task, NumPy vectorized
frontiers, float64 log evidence and float32 classifier inputs.
One shuffled measurement per arm, raw ns. Local includes archived
observations, construction, checks and execution. Charged adds
archived data and new fits per 128 tasks. All 30 fits reached the
epoch limit. Excludes imports, logging, evaluation and archive I/O.
No energy, RSS or H1–3 inference. The independent audit checked
15360 frontiers (scalar probability products within rounding
tolerance), 1536 products and 196608 predictions. Tie scores were
not independently recomputed. R329 summary reproduced byte for
byte and 24 sampled nonlearned paths matched after refactoring.
