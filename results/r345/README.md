# R345 · Retrieval recovered the target, ranking did not

[Protocol](../../research/R345.md) · [Host](meta.json) · [Raw](tasks.jsonl) ·
[Intervals and costs](summary.json) · [Ranks](ranks.jsonl) ·
[Loss attribution](diagnosis.json)

Run `bash scripts/replay_r345.sh /tmp/new-r345` with R343 archives,
R181 training arrays and fits, Python, NumPy, SciPy, scikit-learn,
GCC/G++ and AVX2/POPCNT Linux. Collection revision b59a5fa.
Reused synthetic graphs, fresh word tests. No transition graph overlap
between the 16384 canonical training rows and 3072 R343 tasks.

Primary sample, first 256 per R343 seed. D supplies the same 36
initial and twelve sequential noisy answers to every method. B is
the first minimum over the prefix bank. X reopens the entire index
at 48. R replaces B only on strictly lower error. A decodes one
breadth-first legal table with R181. U/G/K share eight rounds of
164 local candidates and refit masks. G changes U's first random
start to A's graph. K starts at the best four distinct bank graphs.

Method | Exact /768 | Word % | Local ms | Charged ms
---|---:|---:|---:|---:
B | 680 | 98.704 | 5.49 | 6.30
R | 680 | 98.699 | 10.07 | 10.87
X | 679 | 98.691 | 10.05 | 10.85
A | 0 | 63.339 | 5.87 | 37.59
U | 255 | 85.237 | 21.67 | 22.48
G | 328 | 87.847 | 21.68 | 53.40
K | 680 | 98.723 | 23.85 | 24.66

* H10 PASS against random starts only. G gained 147 and lost 74,
  +9.51 exact points (99% paired interval +4.56 to +14.45).
  K beat both at equal local candidate count. All methods already
  paid for B during acquisition. Keep B on this workload.
* H08 FAIL. A executed but recovered no languages. Its passive
  training distribution differs from these adaptive traces.
* H06 UNCERTAIN by the registered degeneracy rule. R changed two
  models with zero gains and losses. No evidence for paying to reopen.

## Conditional diagnostic

Of all 3072 R343 tasks, 82 lacked the target in the first 1024.
These include 24 primary tasks. The other 58 never enter the main
estimates. Reopening returned the target in 73 of 82 new shortlists.
Median global target rank was 53. Neither X nor R recovered any.
The 48-answer error objective strictly preferred another language
in 68 cases and tied the target for first in 14. Thus no unique
minimum identified a missing target. G visited an equivalent fitted
machine in seven cases and selected one, versus 11 and two for U,
27 and one for K. This is a conditional limitation of this evidence
and loss. It does not establish impossibility under a different
question policy. Next test whether reserving probes for alternatives
outside the initial shortlist improves exact recovery at fixed budget.

## Verification and costs

Separate R177 scalar enumeration scored all legal masks over 160675
graphs for each of 826 tasks, verifying the winner and target rank.
Independent replay checked 2478 search paths, 5782 product comparisons
and 740096 predictions. R coverage describes the reopened bank.
K/G/U coverage counts equivalent fitted models before final selection.
One pinned CPU, unmanaged clock, GCC -O3 AVX2 index, Python/NumPy
local search, float32 MLP input, integer DFA execution, batch one.
One shuffled measurement per path. Raw ns include shared acquisition,
construction, validation and 128 length-70 queries. Charged adds
index setup and applicable historical R181 data, training and load
per 256 tasks. Imports, archive I/O, harness, test scoring and audit
excluded. Backend and historical host effects remain. No energy,
RAM or H1–3 claim. Only 11 bytes reach execution.
