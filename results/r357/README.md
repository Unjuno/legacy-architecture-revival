# R357 · Reranking fixed proposals

[Registration](../../research/R357.md) · [Replay](replay.gz)
· [Fresh graphs](tasks.jsonl.gz) · [Host](meta.json)
· [Decisions](summary.json) · [Post-registration error analysis](misses.json)

Run `bash scripts/replay_r357.sh /tmp/new-r357` from a full checkout
with predecessor archives, Linux AVX2/POPCNT, G++, Python, NumPy,
SciPy and scikit-learn. Collection revision 2af594f. One pinned CPU,
2300 MHz snapshot with uncontrolled clock, single BLAS/OpenMP thread.
Separate the historical 768 graphs from the fresh 768. Each graph
receives 48 H64 answers (1% flips through length six, 9% above),
with 64 independent calibration flips per length per 16 graphs.
Uniform length-70 test words use seed key + 957000000.

B uses the lowest integer weighted error in the acquisition bank.
J uses its graph and three random starts. It scores 8 × 164 proposals
including duplicates, fitting acceptance masks by unweighted majority.
W rescores exactly those fitted machines, preferring J on ties then
lexicographic bytes. F uses B unless W strictly improves weighted loss.
Cost arrays list J, W and B weighted errors respectively. Fresh totals
in ns include setup once, calibration per cohort, common acquisition,
B selection, applicable search and rescoring plus scalar execution of
128 strings per graph. W includes scoring B in the same batch as F.
No model calls after selection. Excludes build toolchain, data I/O,
unused controls, test references and audit. Power and peak RAM unmeasured.

The audit reconstructs J's scalar search, refits masks, rescores the
bank and every distinct proposal by prefix traversal and repeats the
product and word checks. It trusts question choice, calibration weights,
retrieval and random starts. The descriptive miss check uses the fact
that equivalent classifiers incur identical cost on every observed reply.
Gold is used only for evaluation.

|Path|Replay exact|Fresh exact|Fresh word %|Fresh total s|
|---|---:|---:|---:|---:|
|B bank|702|718|99.365|6.900|
|J search|704|716|99.372|20.833|
|W rerank|706|716|99.379|27.484|
|F fallback|705|717|99.393|27.507|

W recovered two of the prior 45 covered misses without loss. Of
the rest, 13 tied a wrong winner and 30 scored strictly worse.
On fresh data W rescued one of 34, leaving nine ties and 24 strictly
worse. One former success became a failure. Ties alone cannot explain
the shortfall. The data do not establish irreducible ambiguity.

Fresh paired differences in percentage points (99% cohort bootstrap):

- W−J 0.00 [−0.52, +0.52], one gain and one loss.
- F−B −0.13 [−0.65, +0.39], one gain and two losses.
- F−J +0.13 [−0.39, +0.65], two gains and one loss.

All three FAIL at the registered +1 point threshold. Only two or
three discordant tasks per contrast make percentile tails fragile.
Treat decisions as exploratory, especially for rare reversals.
B recovered the most exact languages at lowest cost. F had slightly
higher sampled word accuracy, a separate descriptive outcome.

Next retain B and replace some final novel questions with repeated
measurements where rival machines disagree, holding 48 replies fixed.
This tests whether noisy observations can be corrected before ranking.
No teacher speed, H1–H3 or historical conclusion follows.
Audit passed on 1536 searches, 6144 products and 786432 labels.
