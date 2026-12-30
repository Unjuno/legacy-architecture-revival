# R474 · Optimize for adoption under a bounded error budget

[Exploratory protocol](../../research/R474.md) 5084e5c · [Policy](policy.json)
8b4607a · [Outcomes](outcomes.jsonl.gz) · [Audit](summary.json) 00c48e0

**Local H06 PASS under at most one reversal.** With the R471 first
six probes fixed, the best clean-preserving last three comparisons
recover 384/480 single-slot cases, up from 112 for R473 U and 64
for V. Hold 96 and install zero wrong. All 48 clean orders pass,
unlike R473 Q. No learned model was needed.

|Conditional law|Correct %|Wrong %|Held %|
|---|---:|---:|---:|
|Independent 5%|86.245|5.903|7.852|
|Cyclic adjacent mixture|77.500|17.708|4.792|

This policy can mistake a multi-error history for a different
unambiguous order. Under adjacent errors V had zero wrong and
75% correct. Prefer V to this tree when adjacent error risk is
material and abstention is cheap. Neither is validated on real
semantic inputs. Next test a decoder constrained by an explicit
wrong-installation budget across both noise laws.

## Conditional optimum

Each strict answer history defines two sets of orders with zero
and one disagreements. A new answer retains matching orders and
moves newly contradicted clean orders into the one-error set.
Discard further contradictions. After nine strict replies install
only if one order remains. A final tie probe is assumed unchanged
in this experiment. The same R472 tie guard must be applied before
any use outside the simulated three-field grammar.

Score a singleton by (1,0) if clean or (0,1) if damaged, others
by (0,0). Each order and strict error position yields one history.
For every allowed question add its two child scores and maximize
lexicographically. The subtrees have independent choices, so
backward induction gives an optimum over these last three probes.
Questions range over 13 nonzero patterns modulo reversal. The
64 initial branches sum to (48,336). Add 48 unchanged tenth-slot
reversals to obtain 384. No stronger bound on other initial probes
or unrestricted queries follows.

## Reproduction

```sh
OPENBLAS_NUM_THREADS=1 taskset -c 0 python scripts/r474.py /tmp/new474
python scripts/report_r474.py /tmp/new474
```

Use R473 inputs and environment. Only the first six observable
question and reply pairs supply prefix keys. No target frequencies
or error labels enter planning. The six binary replies index a
tree of [question, losing child, winning child] with integer leaves
(−1 holds). Outcomes store order, mask, key, three probe responses
and decision. Tenth reply is always a tie. Exact weights as in
[R473](../r473/README.md), N is the denominator. One CPU 0 planning
pass took 50.80 ms over 3027 memoized states excluding prefix input,
export and audit. No timing claim. Independent tuple scoring with
1000 points per clean and one per damaged recovery verified all
64 optima (at most 432 strict single cases). Both archived summaries
reproduced byte for byte. Exploratory reuse of R473 after inspecting
its failures, no independent generalization inference.
