# R329 · Partial consistency helps, learned tie breaking remains uncertain

[Protocol](../../research/R329.md) · [Frontiers](tasks.jsonl) ·
[Summary](summary.json) · [First losses](drop.json) · [Host](meta.json)

Run `bash scripts/replay_r329.sh /tmp/new-r329` with R327 retry arrays
and logs and R152 panel. Join by key to the first 128 R327 retry
tasks per block. This synthetic replay uses the same 48 noisy
observations and 128 length-70 evaluation words per task. It
reuses the three training seeds and disjoint R327 topology split.
All 30 refitted heads reached the ten-epoch limit.

Keep up to 32 legal prefixes per depth. R uses random priority,
L cumulative negative log probability normalized over legal moves.
C and H first minimize observed contradictions, breaking ties by
R and L respectively. For each word whose entire path is known,
count its label at the terminal state. Sum the smaller label count
per state. Any completion incurs at least that many errors, since
resolved paths cannot change. Partial scores can favor candidates
that leave many paths unresolved. At depth ten all arms minimize
this score and fit majority acceptance, rejecting on ties.

Arm | Word % | Graph retained | Graph chosen | Exact /384 | Expansions | Local ms | Charged ms
---|---:|---:|---:|---:|---:|---:|---:
R | 75.54 | 1 | 1 | 1 | 859.2 | 3.38 | 3.38
L | 73.87 | 0 | 0 | 0 | 979.5 | 4.40 | 35.22
C | 81.66 | 53 | 46 | 45 | 975.4 | 11.28 | 11.28
H | 82.10 | 61 | 52 | 51 | 985.6 | 12.82 | 43.65

Local H06 PASS. H gained 8.23 word points over L. All three
paired 99% lower bounds exceeded four points. H10 UNCERTAIN.
H gained 0.44 points over C, with all intervals crossing one point.
H09 FAIL. All H/C charged time lower bounds exceeded 3.14.
Even before amortization H had higher mean local cost than C.
On these keys archived R327 greedy P recovered zero languages
(59.02% word accuracy), indexed C recovered 213 (94.25%).
Prefer the index where practical. R329 C is the smaller search
control, distinct from the archived indexed arm.

Post hoc, H lost 323 true graphs during pruning. At first loss,
183 tied the retained boundary and 140 had strictly more errors.
C lost 194 to ties and 137 strictly. For H only nine retained
targets lost final selection and one selected graph had a wrong
mask. The local legality finding in R328 does not imply that a
complete target survives a bounded beam. Next test penalizing
unresolved paths using a noise-aware likelihood at the same width,
with and without the learned tie breaker.

One pinned CPU, unmanaged clock, one shuffled run per arm, NumPy,
float32 head inputs and integer counts. Batch one task with
vectorized beam. Raw ns. Means include archived observation time,
construction, format checks and scalar execution. Charged adds
archived data creation and refitting per 128 tasks. Full single-task
costs and ranges in summary. No imports, archive I/O, evaluation,
peak RAM or energy. Equal width permits different expansion counts.
The independent audit checked legal membership and sizes of 15360
frontiers, consistency priorities where used, final masks, 1536
product comparisons and 196608 predictions. It does not independently
recompute learned tie scores. H1–3 remain open.
