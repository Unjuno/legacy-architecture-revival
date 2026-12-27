# R336 · Exact lazy admission before weighted voting

[Registration](../../research/R336.md) · [Raw](tasks.jsonl) ·
[Summary](summary.json) · [Misses](misses.json) · [Host](meta.json)

Run `bash scripts/replay_r336.sh /tmp/new-r336` with R334 and its
exclusion dependencies. Three new synthetic blocks 33601–3 of 256,
excluding 46861 prior transition tuples. R334 N selects 12 questions
after 36 common observations. L keeps N questions and rescores all
1024 rows at the end. E and D allow every row to affect questions.
All arms use the same 5% noise bits by reply position. Raw pool
rows store initial mismatch count, ten transitions and mask as bytes.

## Why the sequences coincide

At a question boundary let m be the best current mismatch count.
Rows of loss m vote with weight 19 and those at m+1 with weight
one. Other rows have zero weight. D admits rows in increasing
initial loss through m+1, replaying prior replies on entry.
At the first question m is known from the sorted pool. Any omitted
row already has at least m+2 errors. After one reply an existing
winner has at most m+1, so the next minimum remains computable
from admitted rows alone. This establishes the invariant by
induction, including the final winner. For identical tie priority
and answers the two algorithms therefore ask identical questions.
The guarantee is limited to this shortlist and weighting rule.
D reserves space for all rows, so fewer computed votes do not
establish lower peak memory.

## Paired measurements

Arm | Exact /768 | Word % | Active ms | Total mean ms
---|---:|---:|---:|---:
N narrow | 657 | 97.90 | 0.798 | 5.512
L late | 663 | 98.18 | 2.801 | 7.631
E eager | 681 | 98.62 | 1.687 | 6.455
D lazy | 681 | 98.62 | 1.117 | 5.839

H06 local UNCERTAIN. D changed question traces on 289 tasks
versus L. Exact recovery gained 27 and lost nine (+2.34 points).
No block cleared the one-point lower bound. H09 local UNCERTAIN.
D matched all E traces, models and labels. Mean time fell 9.55%,
but two of three 99% ratio intervals crossed 0.95. D expanded
on 457 tasks. Mean rows materialized rose from 108 to 350.
N remained faster when lower recovery was acceptable.

Post hoc, 21 D failures lacked the target machine, 24 lost ties
and 42 had a strictly worse score. Next test whether repeated
noisy probes help when the most likely candidates disagree on
previously queried words, at fixed total answers and against
unused-only acquisition. H1–3 and teacher comparisons remain open.

One pinned CPU, clock unmanaged, batch one, GCC -O3 AVX2 indexed
scan and integer voting, NumPy late rescoring. One shuffled run
per task and arm. Raw ns. Charge setup / 256, shared initial
observations and scan, active questions, selection, format check
and 128 scalar length-70 predictions. Exclude imports, compilation,
logging and evaluation. No energy or RSS comparison. L timing
includes a different rescoring backend. Independent verification
checked 9216 admission counts, 3072 traces and language products
and 393216 predictions.
