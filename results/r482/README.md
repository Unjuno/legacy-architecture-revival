# R482 · Equal target risks do not imply noise robustness

[Protocol](../../research/R482.md) 55087dfa · [Host and timing](meta.json)
5c54a2b8 · [All decisions](out.gz) · [Analysis](summary.json) 3ac7a472

**Targetwise H06 PASS on the two design laws. All new separations
FAIL.** Before asking any question, sample one of 48 signed coordinate
frames uniformly. Translate every question and invert the descriptor
mapping after acquisition. The same 1023-byte R481 payload serves
all frames. The optional acquire_balanced wrapper requires a random
source. No model is fitted. All probabilities below average over a
fresh frame per task. A fixed frame has no such guarantee.

|Noise|Minimum correct / attempts|Base worst wrong / installed|Balanced wrong / installed, every target|
|---|---:|---:|---:|
|Independent 5%|63.025%|1.232%|0.972%|
|Adjacent|75%|3.226%|0.277%|
|Distance 2|75%|9.091%|4.509%|
|Distance 3|75%|6.250%|3.096%|
|Distance 4|75%|3.226%|1.235%|
|Distance 5|75%|6.250%|1.639%|
|Worst pair law for balanced|75%|16.667%|8.861%|

The point of the intervention is to spread the fixed table's risk,
not to improve its uniform mean. Each physical target maps once to
each possible internal target across frames. The audit verified this
and every returned order against R481, including all holds. This
assumes the teacher permits sign and axis changes and the mask law
does not depend on the frame. It need not hold for natural questions.

## Worst paired channel

Keep 75% clean and 25% two reversals. Each slot must flip with
probability 5%. At each fixed distance rotate the pair uniformly on
a cycle of ten slots. For arbitrary allowed pair weights conditional
on two reversals, each slot has incident mass 0.2. Multiplying the
symmetric zero-diagonal matrix of unordered pair probabilities by
five gives a doubly stochastic matrix. By the Birkhoff–von Neumann
theorem it is a mixture of permutations without fixed points.
Conversely selecting a uniform slot and pairing it with its image
under a derangement is feasible. Cost is symmetric. No two-flip
case recovers the true order here. Correct adoption stays 75%, so
maximizing wrong mass maximizes conditional error.

The cost matrix counts wrong targets per pair among 48. Subset
dynamic programming found an assignment with sum 140. An independent
enumeration of all 10! permutations with forbidden diagonal verified
the maximum. Conditional error is 140/(1440+140). The base column
uses this same law, not a separate maximization.

## Reproduction

```sh
python -S scripts/r482.py /tmp/new482
python -S scripts/report_r482.py /tmp/new482
python -S scripts/check_r482.py /tmp/new482
```

CPython 3.12.14, integer operations, one Xeon 8573C core 0, reported
2300 MHz unmanaged, one acquisition per call. Timed 49152 calls three
times, shuffled orders. Base median 403 ms (398–466), balanced 412 ms
(363–672), including simulated answers, random choice and translation,
excluding payload loading and logging. No speed gate. Census bytes
index frame, target, then ten-bit mask (low bit first reply), zero
holds, otherwise one plus R471 order ID. Summary counts are correct,
wrong, held. Exact enumeration, no sampling interval. See R483–484
for the limit even when the entire policy can change.
