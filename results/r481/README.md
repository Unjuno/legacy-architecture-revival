# R481 · Question order matters under correlated errors

[Exploratory registration](../../research/R481.md) 91fb72f ·
[Policy](policy.json) 5693c7f · [Summary](summary.json) c154fbd ·
[Individual outcomes](out.gz) · [Fixed interpreter](../../experiments/faustus_minimal/priority_policy.py)

**H06 PASS on both synthetic design laws under a uniform prior.**
Keep the R480 price-one accepted signed multisets. Reordering reduces
wrong decisions on the 480 adjacent pair cases from 28 to four.
All independent-law per-target counts are identical.

|Reversal law|Correct / attempts|Held / attempts|Wrong / installed|Worst target wrong / installed|Targets above 1%|
|---|---:|---:|---:|---:|---:|
|Independent 5%|63.025%|36.356%|0.972%|1.232%|20/48|
|Adjacent mixture|75.000%|24.792%|0.277%|3.226%|4/48|
|Independent 10% stress|38.742%|59.275%|4.868%|5.966%|48/48|

Adjacent mixture draws clean answers with probability 75% and
otherwise reverses two cyclically adjacent slots chosen uniformly
among ten pairs. A tie reversal has no effect. Rows cover all
48 × 1024 masks weighted exactly. No sampling interval. The R480
price-one conditional error was 1.907% on the adjacent mixture.
This follow-up uses the known channel during optimization and
does not establish resistance to unknown noise or target frequencies.

## Mechanism and checks

Each accepted path specifies a target and a multiset of oriented
comparisons. No accepted path contains both orientations of one
comparison. To keep all remaining paths possible, the next question
must occur in every remaining multiset up to sign. Partition by sign,
remove one occurrence and recurse, holding on unused branches.
Propagate the set of target and adjacent-mask pairs consistent with
the ordered history. At each accepting leaf count the surviving
pairs assigned to the wrong target. Minimize their sum. Clean paths
remain accepted. Independent likelihood products do not depend on
the ordering. Correlated masks refer to slots, so their outcomes
can change. The replay checks the multiset invariant, exact per-target
independent counts, clean answers and adjacent errors.

```sh
taskset -c 0 python -S scripts/r481.py /tmp/new481
python -S scripts/report_r481.py /tmp/new481
python -S scripts/check_r476.py /tmp/new481/policy.json
```

Use the archived R480 price-one policy. Same machine as R480,
CPython standard library and integer arithmetic. One pinned
offline reorder took 29.93 ms over 627 cached states, excluding
R480 creation, file I/O and validation. Replay summary reproduced
byte for byte. All 512 paths and 1536 guard cases passed the runtime
test. Out file format follows R480. The packed policy uses 1023
bytes excluding interpreter and order vocabulary. Acquisition
needs an answer provider, then R471 bind can execute a selected
descriptor without that provider. No measured end-to-end teacher
advantage. Before deployment test whether individual conditional
caps can be attained without the uniform prior, including on the
targets with the highest observed risk.
