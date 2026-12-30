# R120: independent-block replication of active DFA membership acquisition

Status: **PREREGISTERED; no R120 task data generated**.

## Motivation and scope

R119's registered numeric gate passed by a large margin, but its three task blocks were chunks of one without-replacement draw, not three independently sampled blocks. R120 repeats the same frozen acquisition policy and query budgets on three independently seeded within-block samples from the same 56,014-DFA grammar. This directly addresses the sampling limitation without changing the policy, endpoint, or thresholds.

## H/T/D/C/U

- **H:** Starting from 12 random membership observations, active balanced-split queries increase exact-language recovery by at least 5 percentage points over random additional queries at total Q=24, with paired task-bootstrap 95% CI lower bound above zero in each of three independently seeded 512-task blocks.
- **T:** Freeze R120 runner and verifier before data generation. Sample 512 distinct canonical DFA catalog indices without replacement within each block using independent deterministic RNG seeds `1202026 + 10007*b` for b=1,2,3. Cross-block overlap is allowed because blocks are independently drawn. For each target, sample 12 initial word IDs uniformly without replacement; active and random arms share these. Random adds a fixed shuffled sequence; active chooses the unused word maximizing `min(n_positive,n_negative)` over current consistent candidates, ties by smallest word ID, and uses the smallest unused ID if every split is zero. The fixed lexicographic-first candidate is the executor output. Report nested total query budgets Q=12,16,24,32. The DFA oracle answers only requested membership queries. No test rows or trainable model.
- **D:** Primary Q=24 paired exact-language difference, by block. `SUPPORTS_ACTIVE_ACQUISITION` requires point difference >= +0.05 and paired 95% CI lower bound >0 in all three blocks. `FAIL_NO_ACTIVE_GAIN` requires all three upper bounds <=0. Otherwise `UNCERTAIN`. Same PCG64 bootstrap seed 120202612, 10,000 paired resamples within each block. Report exact and unique-candidate rates, full-path CPU, median/p95, total run CPU/RSS, oracle calls and all task outputs. No pooled-block primary claim.
- **C:** Policy may exploit this finite grammar; active split maximization can require costly search; R119 may have inspired the unchanged policy; grammar or query-vocabulary shift may reduce benefit; active computation is compared on one host.
- **U:** Blocks are independent sample draws with replacement across blocks and without replacement inside each block; repeated catalog structures across blocks are allowed and reported. Bootstrap task pairs within block. No energy or monetary measurement. No hardware-independent efficiency claim.

## Fixed algorithm and exclusions

R110 grammar, packed candidate filtering, exact DFA equivalence and final selector are fixed. Both arms use the exact same query count at each budget. Query selection, oracle call, candidate update and final selection are included in route timing. Grammar/table construction is reported separately. R120 makes no comparison to generative models and no historical-cause, H2 or H3 claim.

## Reproducibility

Builder refuses overwrite and binds exact R110, runner and protocol hashes. Independent verifier rebuilds block sampling, initial queries, every oracle response, random order, every active split choice, candidate counts, final DFA equivalence and paired intervals without importing the R120 runner. Preserve failures and partial results. CPU cap 1,800 process CPU-s and RSS cap 1 GiB; one process/CPU thread. No external model, API, data, GPU or confirmation set.
