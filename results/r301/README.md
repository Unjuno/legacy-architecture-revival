# R301 · Same final tables with 641 fewer answers

**H02 PASS. H09 UNCERTAIN.** The tie-aware rule T stopped early on
298/384 tasks, saving 1.67 answers per task. Each block's 99% lower
bound exceeded one answer. All 3456 standalone acquisitions returned
the corresponding R300 full table. This preserves its 318 exact
recoveries and 97.73% archived word accuracy by identity. It does
not guarantee that the catalogue contains the true machine.

|Policy|Answers per task|Mean build ms|Median ms|With 1 ms per answer, ms|
|---|---:|---:|---:|---:|
|F full|48.00|5.996|4.643|53.996|
|S strict|46.79|6.072|4.628|52.864|
|T tie-aware|46.33|6.019|4.469|52.349|

T saved 177 more answers than S. With local synthetic answers the
T/F time ratio intervals [0.906,1.096], [0.920,1.163] and
[0.906,1.051] all include both 0.95 and 1. Initial acquisition and
scanning averaged 3.29–3.46 ms before any optional question. The
last column adds a hypothetical serial delay. Prefer T when answer
count matters. No local speed advantage established. The initial
index setup of 1034 ms is separate and common to all arms.

## Scope and replay

Run `bash scripts/replay_r301.sh /tmp/fresh301` with the R300
environment and tracked results/r300/tasks.jsonl available. See
[protocol and proof](../../research/R301.md), meta.json and the
wrapper for compiler and host. Linux single pinned thread, uncontrolled
clock, one task per build, uint8 states and native integer losses.
Raw elapsed and initial durations are ns. Summary elapsed vectors
list mean, minimum, median and maximum of task means in ms. Three
rotation positions share tasks and hardware. H1–3, peak, energy and
deployment NOT_RUN. This is a replay, not fresh topology evidence.

The first launch lacked the sparse-checkout R300 input and produced
no measurements. Restored the tracked file. The first analysis
failed on a full-budget tie without a strict certificate. Corrected
the audit to default to all eight optional answers in that case.
All original timings were retained. Independent scalar replay checked
each gap, trace and stopping position. Exhaustive tests checked 2040
certificate decisions against all future per-candidate error counts
for one to four candidates, losses zero to three and one to three
remaining questions.

Next evaluate an exact shortcut before scoring all candidate votes.
With a unique high-weight leader, only questions on which a rival
disagrees can improve the split. Verify exact question parity and
charge any indexing cost before claiming a speedup.
