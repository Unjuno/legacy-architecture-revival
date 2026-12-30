# R402 · One noisy question on a global tie

[Protocol](../../research/R402.md) · [Environment](meta.json) · [Sample paths](tasks.jsonl)
· [Per-task expectations](audit.jsonl) · [Summary](summary.json)

Run `bash scripts/replay_r402.sh /tmp/new-r402` with Python and NumPy.
Collection 4fa5a73. Reuses 384 R400 synthetic logs and exhaustive
R401 tie sets. B keeps the first minimizer at 48 replies. Only the
22 tied tasks get a 49th reply in T and R. No question repeats.

T maximizes the number of yes/no candidate pairs separated by a
word times squared reliability. Reliability in percent units is
100 minus twice the flip percentage (1 through length six, 9 for
length seven or eight). Smallest word ID wins ties. R selects
uniformly among the same 463 unused words. Both take the first
consistent minimizer or keep B if none agrees. T separated at
least one pair on every tied task. The original candidate set
remains fixed. This is not a 49-reply global refit.

|Policy|Expected exact /384|Gains vs B|Losses vs B|Three sampled counts|
|---|---:|---:|---:|---|
|B no extra reply|348|0|0|348 each|
|R uniform|348.303|0.315|0.012|348, 348, 348|
|T discriminating|355.640|7.680|0.040|356, 355, 356|

The independent audit integrates both responses for every unused
question with integer probability weights. The R mean is over all
463 choices per tie. The three paths share noise uniforms within
task and seed, and are separate from the primary expectations.
Ideal choice within the original set reaches 361. The 23 missing
targets remain unreachable. Results are conditional on this noise
model and task panel.

* T minus R +1.91 pp [0.665, 3.401], UNCERTAIN at +1 pp.
* T minus B +1.99 pp [0.721, 3.523], UNCERTAIN at +1 pp.

Both central 97.5% paired intervals exclude zero and cross the
registered practical margin. Only T versus R matches reply budget.
T versus B includes the value of another observation. These data
cannot establish a causal advantage over R401 learned selection
at 48 replies. Next replace the last of the original 48 replies
with a discriminating query among 47-reply optima, then re-solve
over all tables. Compare with the original last question.

## Costs and checks

Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot, CPython
3.12.14, single thread, batch one, integer scoring. Sum per-tie
median elapsed times over three seeds × three randomized repeats:
T 60.91 ms (60.79 ms choosing), R 0.64 ms including random generator
setup. Includes simulated reply and update. The same 22 external
responses would be needed for either policy. No real waiting time,
upstream reconstruction, audit, power or memory charge included.
The R401 shared enumeration was measured separately. No learned
model runs. A second complete replay reproduced all non-time summary
fields. The checker independently expands state trees, verifies
choice, response, first compatible winner and product equivalence.
