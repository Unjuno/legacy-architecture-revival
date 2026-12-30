# R241 | Who should get four more answers?

**H06 UNCERTAIN** under [6fa27d0](../../research/R241.md). Keep the tied-leader rule for now.
On [R240](../r240/README.md) replay, the learned allocator transferred 57 of
194 slots to tasks with a strict majority. It gained 90 correct words there
but gave up 121 among displaced tasks. Across 768 tasks, 23 improved,
27 worsened and 718 tied versus the original allocation. No new teacher
or execution advantage was tested.

|Policy, 776 extra answers|Correct on 49,152 words (%)|Equivalent DFAs /768|Final banks without majority|Build components (s)|
|---|---:|---:|---:|---:|
|Tied leaders|96.802|606|65|4.429|
|Leading likelihood uncertainty|96.802|606|65|4.429|
|R239-trained trees|96.739|598|107|4.753|
|Hindsight, diagnostic only|97.998|622|–|–|

Uniform random task choice adds 265.41 correct words in expectation over
stopping at 44, versus 618 for tied leaders. Hindsight ranks by realized
word gain, including negative gains, subject to each block's quota.
Among 574 majority tasks, 70 missed at least one word. Extending all 574
would improve 51 and hurt 11 for a net 425 words at 2,296 additional
answers beyond the tie policy. Majority is a property of a truncated vote.

|Block|Slots|Learned minus tie, pp [paired 95%]|
|---|---:|---:|
|24001|61|+0.128 [−0.171, +0.415]|
|24002|65|−0.238 [−0.702, +0.238]|
|24003|68|−0.079 [−0.482, +0.330]|

The simple score cannot change selection here. A tie implies leading
share at most half. With a unique leader, at most 15 competitors each
carry at most 1/19 of its weight. Its share therefore exceeds half.
Learning can cross this boundary but leaves more expensive nonmajority
votes for r233.build. Packing plus compilation rose from 544 to 847 ms.

## Reproduction and cost boundary

Run `bash scripts/replay_r241.sh /tmp/new-r241` from the repository root.
Use versions in meta.json and the R240 native build flags in the script.
The checker independently verified all 768 query sequences, vote banks,
compiled labels and equivalence outcomes. All 194 prior extensions matched
apart from timings. Summary reproduced byte for byte from saved observations.
allocations.jsonl records learned then simple selections before replay.
runs.jsonl joins R240 by key. No task-specific model runs at deployment.

components.json sums recorded R240 initial costs, scoring, R241 selected
queries and final packing/compilation once. This mixes sessions and omits
sorting, feature extraction for the simple score, setup, historical R239
data acquisition and evaluation. Add 232 ms for a fresh fit or divide that
cost across panels sharing the model. These partial costs cannot establish
break-even. Single CPU thread, uncontrolled clocks, float64 scores, byte
tables, native 64-word batches. Three groups of 16 calls per model per task
gave median task latency near 1.79 µs for both allocations (range 1.66–11.71).
Replay RSS includes training and logs. Energy and deployment peak unmeasured.

Next test a matched quota using predicted disagreement on independent
long probes to distinguish damaging errors with identical loss profiles.
Use fresh topologies before any confirmatory claim.
