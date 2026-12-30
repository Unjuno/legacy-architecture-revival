# R364 · Exact early rejection on the cached panel

[Registration](../../research/R364.md) · [Logs](tasks.jsonl.gz)
· [Host](meta.json) · [Contrasts](summary.json)

Run `bash scripts/replay_r364.sh /tmp/new-r364` from a complete checkout
with earlier archives, Linux AVX2/POPCNT, GCC/G++, Python, NumPy,
SciPy and scikit-learn. Collection f9d2a83. One pinned CPU,
2300 MHz snapshot, uncontrolled frequency, one BLAS/OpenMP thread.

B uses the R323 scan. P uses the same R222 template and R314 layout
with an additional test after the first 24 cached endpoints. For
each transition graph, independently choose the cheaper acceptance
bit per state for these answers, ignoring minimality. Summing each
state's minority count gives a lower bound in mismatches. Any valid
acceptance mask and the remaining 12 observations can only add cost.
After filling the bank, reject a block of 32 transition graphs when
no bound is below the current worst retained cost. Ties cannot displace
earlier canonical entries. The cutoff cannot increase. All partial
signed counts lie within ±36 and fit int8. Surviving blocks reuse
partial counts. This changes work per graph, not catalogue size.

Fresh synthetic minimal binary five-state graphs, seeds 36401–3,
128 each. R352 H64 simulates 64 calibration flips per length per
16 tasks. Noise is 1% through length six, then 9%. Both paths use
R361 L after retrieval, with 12 more adaptive replies and 128 fresh
length-70 strings executed by an 11-byte integer table. BP and PB
run once each per task, pair order shuffled. Collection checks each
ordered bank byte, trace, machine and prediction across all four runs.
One copy is saved with all timing records and P's last block counters.

Costs in ns include setup once, calibration per group and means of
two independent path executions per task and arm. Local times omit
setup and calibration. Excludes compiler, I/O, references and audit.
No peak memory, energy or teacher measurement. Cohort bootstrap
intervals are conditional on this session and compiler.

|Path|Retrieval s|Charged s|Covered|Exact / 384|Word %|
|---|---:|---:|---:|---:|---:|
|B|1.293|2.688|376|367|99.611|
|P|1.155|2.506|376|367|99.611|

All banks and downstream results matched. Independent verification
checked 1536 timing records, three banks against scalar enumeration,
4608 adaptive decisions and 49152 labels. Retrieval B/P was 1.120×
(99% interval 0.998–1.221) and charged B/P 1.072× (0.998–1.150).
Both are UNCERTAIN at their respective 1.20× and 1.10× thresholds.

P skipped the suffix on 21.85% of blocks on average (median 14.98%).
[Post hoc strata](strata.json) show 1.065× retrieval on 249 tasks
skipping under one quarter versus 1.460× on 42 skipping half to
three quarters. Only nine skipped at least three quarters. These
strata are unavailable before retrieval and do not establish causation.

Keep B as the reference. Next isolate the block constraint by counting
individual surviving lanes before testing a narrower suffix evaluation.
A single surviving lane currently forces all 32 to continue. No
project H1–H3 conclusion follows.
