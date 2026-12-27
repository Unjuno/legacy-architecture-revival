# R318 · Routing by initial loss counts

[Protocol](../../research/R318.md) · [Raw batches](batches.jsonl) ·
[Summary](summary.json) · [Host](meta.json)

Run `bash scripts/replay_r318.sh /tmp/fresh-r318` with R317's input
archives plus results/r317. Three fresh synthetic blocks 31801–3.
Each has twelve 32-task batches. Each task starts with 40 noisy
observations and receives eight adaptive replies before 128 scalar
length-70 predictions. R314 P provides the ordered candidate bank.
N retains the minimum and adjacent loss tiers. W adds the first 64
rows at minimum plus two wherever all 64 are available. H, R and L
choose up to eight eligible tasks. W here differs from R317 W,
which added the entire available tier.

For independent 5% binary noise, an additional mismatch multiplies
the likelihood by 1/19. In units of third-tier likelihood, each
minimum-loss row contributes 361 and each adjacent row 19. H picks
the lowest total, where 64 additional rows carry the highest relative
mass under equal candidate priors. L reverses this ranking. R is
uniform without replacement. With fixed N and W outcomes, each
batch has a multivariate hypergeometric distribution over selected
gains, losses and unchanged cases. Convolution yields the conditional
random baseline. The analysis cross-checks its mean by marginal
inclusion probabilities.

One pinned CPU, unmanaged clock, integer AVX2 GCC -O3 and NumPy.
Raw ns include shared retrieval and observation, one setup charged
per 384 tasks, routing, interactive acquisition, output validation
and execution. Excludes imports, logging, evaluation, test creation
and batch queueing. No training or learned calls. Processing order
varies by seed. H1–3 NOT_RUN.

## Both local tests UNCERTAIN

|Policy|Expanded|Exact /1152|Word %|Mean total ms|
|---|---:|---:|---:|---:|
|N|0|978|98.16|6.63|
|W|520|975|98.21|7.10|
|H|286|978|98.21|6.86|
|R|286|978|98.21|6.84|
|L|286|974|98.13|6.92|

H, R and L each added 18304 rows. H gained one and lost one
relative to N. H06 measured +0.139 percentage points over the
random expectation of 976.40 exact. Conditional probability of
randomly reaching at least 978 was 14.70%. The third block's
interval crossed the +0.5 point gate. H09 mean H/R time was 1.003,
but the first block's interval extended to 1.149. H routing cost
7.44 microseconds per task. Only five tasks changed exactness
between N and W. Sparse effects limit bootstrap resolution.

[Post hoc coverage](coverage.json) uses canonical BFS identity.
N contained 1075 targets. Of the other 77, 26 were outside the
stored bank, 14 had fewer than 64 extra rows available and 26 fell
past the 64-row cutoff. W admitted 11 and recovered one of them.
Four previously correct selections regressed. This constraint
leaves few opportunities even before routing. Prefer N for now.
Next test admitting short tiers and sampling beyond the first 64
under a batch-wide row limit, with a matched random control.

Independent checks covered all 36 allocations, 1152 graphs disjoint
from 27489 exclusions, 5760 product tests and 737280 predictions.
