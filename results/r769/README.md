# R769–771 | Amortizing four-probe panel construction

**Use rare-pair exact search for repeated builds on this task mix.** It recovered the same 268 feasible tasks and rejected the same 32 impossible tasks in 90.68 µs per task vs 283.77 µs for the original exact control. Most savings came from the 32 rejections. On feasible tasks alone mean time fell only from 63.31 to 54.56 µs. The result concerns construction and validation, not runtime inference speed.

## Integration and scope

R743 provides the hidden triple rule, R753 the containment masks and R766 the label permutations. We replayed the R761 245-cost certificate before starting. R768 already closes the clean-depth objective under one lie for all 35 keys. Here the input specifies eight possible keys out of 35. Choose four simultaneous bags without noise. Each bag separates some of the 28 pairs. A complete panel separates every pair. An integer code indexes a 16-entry table, with −1 for unused codes. A deployed artifact is four bag IDs and this table. The independent checker tests all eight keys using triples of positions and verifies feasibility by combining every pair of two-column unions. Model calls occur only during learned construction. These are synthetic restricted vocabularies, not natural-language FAUSTUS tasks.

The generator is multi-output ridge regression on allowed-key and pair indicators, predicting membership of each probe in a teacher panel. Training uses the R769 greedy constructor with exact fallback. Top four gives a direct panel, top 16 followed by greedy gives generation assistance. The decoder is compiled in both, so neither is direct generation of the entire executor. The classical solver uses unresolved pair masks. The original tries probes in decreasing coverage order and removes equivalent gains. The new solver chooses an unresolved pair with the fewest separating probes, branches over those probes and checks that each remaining cell fits the remaining binary codes. Every solution must separate that pair. No learned ranking is used. Both stop at the first solution or prove infeasibility.

## Results and decision log

* R769 **FAIL**. Three fits, 1536 training tasks, 217 infeasible teacher tasks excluded. On 300 held-out tasks direct panels succeeded 15 times vs zero random. Learned-16 succeeded 152 times vs 11 random-16 and 235 full greedy. After original exact fallback all methods solved 257. Assisted/full mean time ratio 1.074 (paired 95% interval 1.033–1.118), missing the <=0.80 target. [Summary](summary.json).
* R770 **PASS**, exploratory on the same 300 tasks. Rare/original exact ratio 0.275 [0.244,0.318]. The additional capacity variant took 1410 µs on average. It also changes enumeration by allowing reordering, so this is not an isolated capacity ablation. [Summary](../r770/summary.json).
* R771 **PASS**, fresh 300 tasks. Rare/original ratio 0.320 [0.279,0.379], about 3.13× on mean build time. The median ratio is much less favorable. [Raw](../r771/runs.jsonl) and [summary](../r771/summary.json).

R771 method | Successful before fallback / 300 | Mean µs | Median µs | Range µs
---|---:|---:|---:|---:
Original exact |268|283.77|50.87|38.51–3726.51
Rare pair |268|90.68|42.05|34.89–1352.69
Full greedy |238|99.46|50.70|41.01–2009.91
Learned top 16 |157|115.53|67.82|37.82–1216.86
Direct top four |7|122.25|73.03|23.07–1171.94

For the last three rows, failed proposals trigger rare-pair search. A correct rejection counts as a correct decision, not a successful panel. The 7 direct successes cannot be credited with the 261 subsequent repairs. The apparent benefit over random proposals in R769 did not transfer into a cost advantage over strong search.

### Cost accounting

Timing starts with a known key list and ends after compilation and replay or rejection. Each ns vector records ranking, selection, first validation and fallback including its validation. Raw files include candidate IDs and final tables. No weights or API are needed for classical builds. R771 shared pair-mask setup took 11.489 ms and the rare-pair index added 8.447 ms. Estimated incremental break-even at the observed mix is ceil(8447.17 / (283.77 − 90.68)) = 44 tasks. This is an estimate from one index build, excluding interpreter imports and static grammar loading. At 100 tasks this implies about 29.0 ms rare vs 39.9 ms original including both applicable setups. Do not extrapolate to a different rejection mix.

Each R769 fit's data generation, teacher construction and training are in train*.json as ns triples. Full costs were 317.42, 278.37 and 244.64 ms respectively, or about 2.80 ms per task on average when shared across 100 tasks per fit. Dense float64 weights occupy 636048 bytes per fit. R771 regenerates and checks identical training labels. Learned construction was already slower than rare search before these offline costs, so there is no observed amortization crossover. No energy, money, maintenance or peak RAM measurement. No claim about H2, general meta-learning or unseen rule grammars.

## Reproduction

Protocols research/R769.md through R771.md. CPython 3.12.14, NumPy 2.3.5, AMD EPYC 9V74, uncontrolled clock, CPU 2, single thread, batch one, Python integer masks and float64 ridge. R769 seeds 7691–7693, test data seeds 7791–7793. R771 data seeds 17701–17703. All 2136 vocabularies distinct modulo 120 label permutations. Three shuffled repetitions, task medians, mean ratios with 10000 paired task bootstrap draws stratified by fit. Inference conditional on these fits and hardware. R770 and R771 use archived R769 inputs so the comparison survives timing changes.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
python scripts/check_r761.py results
taskset -c 2 python scripts/r769.py "$D"
python scripts/check_r769.py "$D" "$D/summary.json"
taskset -c 2 python scripts/r770.py "$D/rare.jsonl"
python scripts/check_r770.py "$D/rare.jsonl" "$D/rare.json"
taskset -c 2 python scripts/r771.py "$D/confirm.jsonl"
python scripts/check_r771.py "$D/confirm.jsonl" "$D/confirm.json"
```

Next test larger vocabularies with a feasibility-balanced sample. Does learning a joint panel distribution help where independent marginal rankings repeatedly choose redundant probes?
