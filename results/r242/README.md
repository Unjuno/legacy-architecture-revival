# R242 | Disagreement improves observed word accuracy at a construction cost

**H06 UNCERTAIN** under [c860a4a](../../research/R242.md). All three estimates
favor disagreement but only one lower bound clears +0.1 pp. Keep the tie
rule when exact recovery or build cost matters.

|Fresh synthetic block|Slots|Swapped|Probe minus tie, pp [95% paired]|
|---|---:|---:|---:|
|24201|62|23|+0.488 [−0.006,1.074]|
|24202|68|22|+0.256 [−0.031,0.623]|
|24203|74|19|+0.610 [0.208,1.019]|

Each policy spent 816 extra labels after 44 noisy answers per task.
Ranking the top-16 banks by minority mass on 128 unlabeled length-70 words
shifted 64 slots to majority tasks, adding 287 correct predictions and
giving up 65. Of 768 tasks, 34 improved, 26 worsened and 708 tied in word
accuracy. The compiled 11-byte DFA went from 47,707 to 47,929 correct on
49,152 independent evaluation words (+0.452 pp), while language equivalence
fell from 590 to 586 tasks. A large gain on one frequently wrong language
can outweigh small losses on several others in word accuracy.

Recorded construction components rose from 3.905 to 6.920 s across 768
tasks. Probe scoring and ranking alone took 2.665 s. Both sums include
initial observations, search, active queries, tie check and final bank
packing and compilation. They omit setup, logging, validation, deployment
and orchestration. Ranking reused the initial bank in the saved trace,
so initial packing for extended tasks is also excluded. These single-run
component sums mix NumPy with native code and cannot establish inherent
speed differences. No new H1–3 decision or generator comparison.

Run `bash scripts/replay_r242.sh /tmp/new-r242` from the repository root.
See meta.json for CPU, versions, setup and collection RSS. Single thread,
uncontrolled clock, integer DFA transitions and likelihood votes, floating
point ranking, simulated 5% flips. The script extends R240 with fresh
topologies, retaining both outcomes in runs.jsonl. Its independent checks
verified 768 traces, votes, outputs, scalar probe scores and allocations.
Join allocations.jsonl by key. Summary fractions use 10,000 paired task
resamples per block with quota recalculation. Next test a native scorer
against this scalar reference before spending more labels.
