# R141 earlier verification — FAIL at one percentage point

[Plan](../../research/R141.md), frozen code f991c1c. R139 synthetic development replay. These rows overlap R140 and the trigger selects a different population. Do not compare aggregate accuracy across cycles as a treatment effect.

|Seed|Eligible|Plain|Random|Greedy|Continue*|Greedy minus random pp [95%]|
|---|---:|---:|---:|---:|---:|---|
|13901|504|485|486|488|489|0.397 [0, 0.992]|
|13902|505|495|495|496|498|0.198 [0, 0.594]|
|13903|503|484|484|486|486|0.398 [0, 0.994]|

Greedy separated the leader from every nearest rival in 1377/1512 cases versus 311 for random. It fixed six errors versus one for random with no regressions against plain. Only five paired outcomes differ between methods. The registered percentile rule fails narrowly, with sparse discordances and zero lower endpoints. This is weak evidence about the population effect. The known R138 failure persisted despite full coverage. Separation counts a single disagreement, whereas reversing a two-answer lead strictly needs at least three net favorable answers.

*Post hoc equal-call control using archived adaptive continuation recovered 1473 versus 1470 greedy, gaining six and losing three against greedy. No superiority claim. Continue ordinary voting as the reference. Next compare offline learned and classical question selection at earlier low-margin prefixes where corrections remain possible, with downstream accuracy as primary.

Same CPU environment, timing boundaries and packed/set replay as [R140](../r140/README.md). Median incremental greedy cost 263–265 µs versus 238–244 µs random. No matched timing for archived continuation. Audit contrasts here are exact accuracy differences. Changes list keys where the selected ID changed, including wrong to wrong. Continuation changes list key and new ID.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r140.py /tmp/new141 --r141
python scripts/check_r140.py /tmp/new141 --r141
python scripts/r141_continue.py /tmp/new141
```
