# R367 · The cost of losing active queries

[Registration](../../research/R367.md) · [Logs](tasks.jsonl)
· [Host and six worker peaks](meta.json) · [Contrasts](summary.json)

Run `bash scripts/replay_r367.sh /tmp/new-r367` with prior archives,
Linux, GCC/G++, Python, NumPy, SciPy and scikit-learn. Collection
e845113. One pinned CPU, 2300 MHz snapshot, frequency uncontrolled,
one BLAS/OpenMP thread. Reuse the three R365 blocks of 128 synthetic
minimal five-state machines. Fresh uniform length-70 test words,
128 per task with seed key + 967000000. An initial analysis script
parsed the line list incorrectly. Corrected before reporting, without
changing any data or thresholds.

A replays R361 L questions from R365, P reconstructs the same first
36 replies and takes 12 unused shuffled words without adaptation.
All simulate 1% flips through length six and 9% above with coupled
uniform draws by position. B uses the same R365 bank for both paths.
S receives only 48 triples of word index, reply and integer weight.
Only PS avoids catalogue dependence during both stages. The experiment
controller also loads the archive for comparisons. No neural generator.

S recursively assigns the ten destinations in canonical discovery
order. During traversal, only count observations whose entire path
is fixed. For each endpoint the smaller of the positive and negative
weight totals lower-bounds loss for any acceptance bit. Adding the
remaining observations cannot decrease this sum. Prune at equality
because earlier graphs and then smaller masks win ties. At leaves
refine acceptance signatures over suffixes up to length three. Starting
with two classes, three strict refinements suffice to separate five
states, and a stable partition cannot refine again. Independent R177
full enumeration checked all 768 optima including tie order. The audit
also verified 768 bank winners, 1536 products and 196608 labels.

|Path|Exact / 384|Word %|Final construction s|Charged s|
|---|---:|---:|---:|---:|
|AB active bank|368|99.550|0.044|2.327|
|AS active stream|370|99.660|8.842|11.121|
|PB passive bank|212|93.563|0.046|1.856|
|PS passive stream|213|93.654|8.611|9.078|

PS−AB accuracy −5.90 points (99% interval −7.26 to −4.55),
FAIL within one point. AB/PS charged speed 0.256× [0.225, 0.293],
FAIL at 2×. AS−AB exact +0.52 points [−1.04, 2.08], UNCERTAIN
at +1 point. Switching A to P lost 157 recoveries with S, 156
with B and gained none. Changing B to S gained four and lost two
on A, gained three and lost two on P. Thus on these archived graphs,
even exact optimization could not offset the lost query information.

Times in ns in JSON. Charges use R365 calibration, shared setup and
mean P-pruned retrieval when a bank is required, plus historical
prefix and acquisition for A or newly measured reply generation for P.
Add current scoring or streaming (including weight lookup), then
Python scalar execution of each 11-byte table. Excludes compilation,
serialization, worker startup, archive handling and reference checks.
Worker wall times include pipes and startup. This mixed-session
estimate is not a simultaneous benchmark. S search object 676 bytes
excluding stack and runtime. Linux worker VmHWM 1736–1740 KiB excludes
the controller, acquisition and verifier. AS still needs the bank.

Retain AB. Next try a compact disagreement committee learned from
training traces to choose the final 12 words without the full bank.
Compare to passive selection under the same S solver and charge
committee training and memory. H1–H3 remain open.
