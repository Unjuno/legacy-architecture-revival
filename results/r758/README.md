# R758–761 | Where learned ordering runs out of room

Use the [R757 one-error task](../r753/README.md) and freeze the multiset of its first thirteen queries **on the all-negative path only**. Each other branch may adapt freely. Every accepted policy must return the correct rule for all 35 keys, clean or with one arbitrary flip. Minimize total clean questions under a uniform key distribution and a 16-question worst-case limit. This is a known finite design problem. The 35 keys are a census, not a generalization test.

## Results

R758 PASS. The [original tree and three interventions](controls.jsonl) isolate the order effect from side-branch priority. Entries are total clean questions over 35 keys.

Order | R757 balance | Clean-first
---|---:|---:
Original |322|309
Greedy marginal coverage |252|249

Reordering alone saved 70. Changing priority alone saved 13, but only three after reordering. Clean-first minimizes the larger clean child then the largest spent count in children containing clean keys. The 249 tree already beats the 252 total of R753 greedy, which required 17 worst-case questions.

R759 FAIL for a 0.10-question advantage of learned proposals over local search. [Trials](../r759/runs.jsonl) and [paired analysis](../r759/summary.json) include all 12 optimizer seeds, with 32 proposals per method per seed. The first eight swaps are shared. The learned method fits a categorical position distribution from elite permutations and samples without replacement. All three use the same backtracking compiler. Only the ordering proposal is generated. No meta-training or direct generation of the whole tree was tested.

Method | Verified proposals / 384 | Mean after selection | Mean at 0.5 s | Median build + check s [range]
---|---:|---:|---:|---:
Random initial-order swaps |368|7.0905|7.1000|0.703 [0.595,0.846]
Local incumbent swaps |368|7.0905|7.0976|0.702 [0.626,0.763]
Learned |378|7.1048|7.1048|0.711 [0.652,0.779]

Local minus learned was −0.0143 questions (paired seed bootstrap 95% interval −0.0214 to −0.0071). Higher construction success did not transfer to shorter selected paths. The interval covers optimizer randomness only. Time cutoffs count proposals fully checked by the deadline with the shared 249 incumbent available at time zero. Timings exclude common setup, imports and logging. Construction includes in-loop updates and validation, with components logged separately. These are exploratory CPU times, not deployment latency or evidence of architectural speedup.

R760 PASS and R761 PASS. A subsequent [lower bound](../r760/bound.json) and [legal tree](../r761/search.jsonl) agree at **245/35 = 7.00**. The best sampled order reached 248, leaving at most 3/35 questions for improvement over that particular result. Relative to 249, five keys got shorter, two longer and 28 stayed unchanged. The tree occupies 2107 bytes in compact JSON. No model is needed to execute it. This conditional optimum does not cover other multisets, different feedback constraints or nonuniform priors.

## Certificate

Let a and b count clean and previously contradicted keys respectively, d be remaining binary questions, and F(a,b,d) the minimum total future clean cost with arbitrary binary tests. A singleton stops for free. A spent-only set fits exactly when b ≤ 2^d and then contributes zero clean cost. Demand (d+1)a+b above 2^d is impossible by transcript counting. If a test accepts i clean and j spent keys, the two children have counts (i,j+a−i) and (a−i,b−j+i). Add a for the current question and minimize the sum of the two child costs over integer splits. Allowing every partition can only lower cost.

For each subset of indexed negative-path slots the contradiction counts are independent of order. Try each next slot, charge the number of remaining clean keys, use F on the positive branch, and continue on the negative branch. After slot 13 use F on the remaining three steps. All 8192 subsets are covered, including duplicate probes as distinct slots. The independent checker instead tries every possible last slot in increasing subset order and reconstructs hit counts from bag positions. R761 realizes the first minimizing order with legal queries attaining the relaxed minima off the path. Both checkers replay all 595 transcripts including padded flip positions.

## Reproduction

Protocols in research/R758.md through R761.md. CPython 3.12.14 standard library, integer solver, floating point proposal probabilities, single-process CPU, AMD EPYC 9V74, uncontrolled clock, batch one, R759 pinned to CPU 2. From repository root, keep assertions enabled. Synthesis reads archived upstream results. Fresh timings and deadline scores may vary.

```sh
D=$(mktemp -d)
python scripts/check_r755.py results "$D/base"
cmp "$D/base" results/r757/replay.json
python scripts/r758.py "$D/controls"
taskset -c 2 python scripts/r759.py "$D/runs"
python scripts/check_r759.py "$D/runs" "$D/summary"
python scripts/r760.py "$D/bound"
cmp "$D/bound" results/r760/bound.json
python scripts/r761.py "$D/search"
python scripts/check_r761.py results
```

Next vary the multiset itself under the same depth constraint. R759's negative result concerns online order learning only. H1–H3, full teacher cost and amortization across new tasks remain open.
