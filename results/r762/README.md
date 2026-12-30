# R762–768 | Removing the fixed-question restriction

Same 35 hidden triples, 126 five-marker bags and one arbitrary inverted response as [R753](../r753/README.md). The optimization target is **clean query count summed over 35 keys**, subject to exact recovery within 16 adaptive queries in every allowed transcript. A clean path has no error. Queries may repeat. The R761 upper witness costs 245. The previous matching lower bound fixed 13 probes as a multiset on the all-negative branch.

**Result. The minimum is 245/35 = 7 clean questions on average at worst-case depth 16.** This holds with arbitrary legal probes, feedback and repetition. The [existing executable policy](../r761/search.jsonl) already attains it. This closes the clean-cost question for the stated finite problem. It does not optimize construction cost, cost when errors occur, latency, energy or performance under other priors.

Decision at clean total | [Plain R765](../r765/runs.jsonl) | [Symmetric R766](../r766/runs.jsonl) | [Independent R768](../r768/audit.json)
---|---|---|---
242 | FAIL | FAIL | implied by 244
243 | FAIL | FAIL | implied by 244
244 | UNCERTAIN (500000 spine limit) | FAIL | FAIL (37576 memo entries)
245 | existing R761 witness | existing R761 witness | PASS, 595 cases

FAIL means the requested total is infeasible. R768 passes its obstruction hypothesis. The two implementations share mathematical assumptions but differ in state representation, transitions, relaxed cost routines and symmetry caching. No generator was trained in this cycle. Under identical observations a learned policy cannot lower the optimum. A useful next comparison would measure amortized construction and verification cost on unseen grammars at fixed quality.

## Screening and relaxation

R762 FAIL. Twelve distinct removable IDs times 125 alternative probes yield 1500 unique single substitutions. On the all-negative path, 1484 leave clean count a and spent count b with 4a+b > 8 at three remaining queries. These cannot fit even padded transcripts. For the other 16, optimizing order with the R760 arbitrary side-branch relaxation yields lower bounds 245 (15) or 247 (one). None can improve. See [screen](screen.jsonl).

R763 UNCERTAIN. Dropping the multiset restriction gives a [relaxed cost of 239](../r763/bound.json). Group keys by number of distinct labels. For each group of size n, let a and b count clean keys and keys already requiring one inverted response. If the chosen bag hits h keys, allow any i clean hits and j spent hits satisfying

    0 <= i <= a, 0 <= j <= b, 0 <= h-i-j <= n-a-b.

All counts are integers. The negative child retains (a−i, b+i−j), the positive child (i, j+a−i). Take the Cartesian product across classes for each legal incidence vector. This forgets shared labels, permitting extra transitions. Charge the current number of clean keys, relax the positive child by [R760](../r758/README.md), and recurse on the negative child until three slots remain, then relax both. The R755 weighted inequality and binary capacity reject impossible states. The relaxation is a lower bound even for model-generated policies using only these observations.

R764 found no affordable legal negative prefix at thresholds 239–242. At 243 and 244 it stopped after 100 unsuccessful constructions each. [These failures](../r764/runs.jsonl) do not exclude alternative side-branch costs.

## Exact budget search

R765 tries every legal bag, merging identical splits. The negative child uniquely determines both children given the parent. A node spends one clean question per still-clean key. Allocate the remaining integer total between children, starting the positive child at its relaxed lower bound and reserving at least the negative child's bound. After finding the first feasible positive budget, larger allowances cannot help the negative branch. General branches use R760 bounds. Only the distinguished negative chain uses R763. Termination follows from decreasing remaining depth.

R766 additionally memoizes failed negative states under all 120 label permutations. Renaming bijects queries and preserves the uniform objective. The programs share the recurrence and lower bounds, so agreement checks symmetry reuse only.

## Reproduce

Protocols are research/R762.md through research/R768.md. CPython 3.12.14 standard library on AMD EPYC 9V74, frequency uncontrolled, one process per search, batch one, integer counts. No training, seeds or random subsampling. Times are single wall readings with possible concurrent load. R764–766 measure threshold search after common relaxation warmup. They exclude imports and output. No deployment speed or RAM claim.

From the repository root run with assertions enabled. For the shortest evidence check run just the last command with a fresh destination. CPU IDs refer to the recorded host.

```sh
D=$(mktemp -d)
taskset -c 2 python scripts/r762.py "$D/screen.jsonl"
python scripts/r763.py "$D/bound.json"
taskset -c 2 python scripts/r764.py "$D/paths.jsonl"
taskset -c 2 python scripts/r765.py "$D/plain.jsonl"
taskset -c 3 python scripts/r766.py "$D/symmetry.jsonl"
taskset -c 3 python scripts/check_r767.py "$D/audit.json" --ordered
```

R767 rebuilds the incidence relaxation from triples of positions, uses an independent arbitrary partition solver and tries set differences and intersections for both children, with no duplicate split removal. It checks every admissible price allocation until success or exhaustion. It also replays the R761 upper witness on 35 × 17 cases (no flip or a flip in any of 16 padded slots). These are exact finite checks, so no sampling interval applies.

The original R767 order hit the 300000-state cap (UNCERTAIN, [record](../r767/cap.json), omit --ordered to reproduce the timeout). R768 keeps that cap, prioritizes low joint bounds then smaller worst branches and stops allocating additional cost to an already feasible positive branch. No change to the objective.
