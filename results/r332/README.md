# R332 · Width, coverage and the cost of rebuilding

[Protocol](../../research/R332.md) · [Raw banks](tasks.jsonl) ·
[Summary](summary.json) · [Host](meta.json)

Run `bash scripts/replay_r332.sh /tmp/fresh-r332` with the R324
exclusion dependencies, R324 tasks, R327 retry training arrays
and R152 panel. Fresh synthetic seeds 33201–3, 128 unique canonical
five-state transition tuples each. Each task supplies one R326 F
log (24 panel and 24 other distinct probes with 5% positional
noise). Compare exact language by reachable product and accuracy
on 128 binary length-70 strings per task.

W uses R330 B with widths 32, 128 or 512. Marginal evidence ranks
partial tables. Complete tables minimize observation mismatches
after majority mask fitting. Ties use the same seeded stream but
candidate counts change with width. I uses the R314 partial index,
1024 shortlisted machines and adjacent mismatch tier after 36
observations, rescored on the remaining 12. Coverage checks only
the target transition tuple. I can contain it without its correct
mask. Raw W rows store ten edges, I rows store initial loss, ten
edges and acceptance mask. The same scalar executor runs each
11-byte model without a generator.

One pinned CPU, batch one, clock unmanaged, NumPy integer paths
and float64 evidence, native GCC -O3 AVX2 index scan. One shuffled
measurement per arm per task. Raw ns. Total includes observation,
construction, format checks and 128 predictions. Charge index
setup once per 128 tasks or once per task for single use. No
imports, compilation, fixtures, archive I/O or scoring. No peak
RAM, energy or H1–3 measurement. Timing contrasts are specific to
these implementations.

## Results on 384 fresh tasks

Excluded 44941 prior transition tuples. Independent scalar checks
verified 1536 final banks and language products and 196608 predictions.
Intermediate pruning was not re-audited here.

Arm | Covered | Chosen graph | Exact | Word % | Mean expansions | Single ms | Shared ms
---|---:|---:|---:|---:|---:|---:|---:
W32 | 205 | 138 | 134 | 89.81 | 878 | 12.17 | 12.17
W128 | 281 | 185 | 180 | 92.31 | 2946 | 29.92 | 29.92
W512 | 334 | 198 | 195 | 93.15 | 9802 | 90.27 | 90.27
I | 346 | 222 | 217 | 94.13 | — | 389.70 | 9.92

H11 local PASS. W512 gained 129 covered targets over W32 and
lost none. The smallest paired 99% lower bound was 21.88 points.
The R331 fixed-bank obstruction is not width invariant. Increasing
width from 128 to 512 added 53 covered graphs but only 15 exact
languages for about three times the mean local cost.

H09 local FAIL. W512 gained 25 exact languages and lost 47 against
I. All three time ratio lower bounds exceeded eight at 128 tasks
per setup. Exact noninferiority alone remains uncertain. The word
gap of 0.97 points does not establish the registered exact criterion.

[Post hoc diagnostics](ties.json) found 85 W512 losses where the
target was retained, tied for minimum loss and had the correct
majority mask. A perfect tie selector could reach 280, diagnostic
only. Another 50 graphs were absent, 48 scored worse and six at
minimum had the wrong mask. Next test one discriminating question
on tied candidates versus a random reply at fixed total budget.

Index setup took 382.77 ms once. Dividing setup by W512's excess
local time gives 4.59 tasks. At these means the index is faster
from five tasks onward. This time-only sensitivity assumes constant
costs, ignores setup uncertainty and cannot establish equal quality.
Prefer the index for repeated tasks. W512 merits consideration for
single use only when its lower measured recovery is acceptable.
