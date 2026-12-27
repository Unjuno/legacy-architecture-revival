# R347 · Better vote balance did not reliably improve recovery

**Retain S.** On 1152 fresh synthetic tasks E gained four exact
recoveries at 49% greater mean time. [Protocol](../../research/R347.md)
· [Host](meta.json) · [Raw banks and outputs](tasks.jsonl.gz) ·
[Analysis](summary.json) · [First divergence](divergence.json)

Run `bash scripts/replay_r347.sh /tmp/new-r347` from the repository
root with R346 archives and prerequisites, GCC/G++, AVX2/POPCNT
Linux, NumPy, SciPy and scikit-learn. Collection revision 270a29c.
Seeds 34701–3, 384 minimal binary five-state machines each. A common
36-answer prefix determines a frozen 1024-machine bank. Each policy
then selects twelve unused words sequentially by weighted disagreement.
Independent 5% flips are coupled by answer position. Deployment uses
an 11-byte table with no generator calls.

Panel | Exact by seed | Total | Word % | Symbols | Mean ms
---|---|---:|---:|---:|---:
S, 475 short | 340 / 333 / 326 | 999 | 98.536 | 297.55 | 5.140
M, 475 mixed | 340 / 339 / 323 | 1002 | 98.643 | 349.45 | 7.743
E, 950 mixed | 338 / 337 / 328 | 1003 | 98.610 | 349.61 | 7.661

Symbols count all 48 questions. M and E asked 5.92 and 5.95
length-16 questions on average. The short candidates have lengths
zero through eight before prefix removal. M uses the first 475
entries of E, which interleaves random long words with S in pairs.
M versus S changes panel composition at fixed candidate count.
E versus M adds both lengths.

**H06 UNCERTAIN** for all contrasts. Paired 99% intervals in points:

* M−S +0.260 [−1.215, +1.823], 25 gains, 22 losses.
* E−M +0.087 [−1.215, +1.389], 17 gains, 16 losses.
* E−S +0.347 [−1.042, +1.736], 22 gains, 18 losses.

**H09 local FAIL.** E/S time ratio 1.490 [1.447, 1.534].
M and E both materialize the same extra vote columns for admitted
machines. Only eligible choices differ. M therefore does not benchmark
an optimized smaller implementation. S uses the original short kernel.
Each task also checks that the extended kernel restricted to S returns
its exact trace and model. Timings exclude that check.

Post hoc, at the first E/S question difference the long word tied
the best short imbalance in 696 tasks (nine gains, five losses).
It strictly improved balance in 439 (13 gains, 13 losses).
Seventeen traces matched. Later decisions differ too, so this split
does not isolate a causal effect of the first question. A more even
split of the weighted hypotheses need not favor the true machine.

Pinned CPU, unmanaged clock, one randomized measurement per path,
GCC -O3 AVX2 integer votes, Python scalar execution, batch one.
Raw ns include shared observations and retrieval charged to each,
panel generation, selection, validation, 128 length-70 predictions
and setup per 384. Exclude imports, compilation, fixtures, scoring
and logging. No power, peak memory, historical or H1–3 claim.

R345–347 give little reason to expand search or question panels
unconditionally. Next test a learned estimate of candidate reliability
against the existing error weights on identical evidence, including
whether a predictor improves over the best classical control after
training cost. Keep new tasks separate from this diagnostic.

Full-bank replay verified 3456 policies and language products and
442368 test labels conditional on the archived banks.
