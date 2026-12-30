# R665–667 | What can changing the predicate decoder fix?

Reuse of [R660](../r660/README.md), English enriched WebNLG development, 535 records, 207 first subjects. The official test remains closed. Results concern membership sets only. All contrasts are exploratory.

## R665 — Fixed-count limit

[Protocol](../../research/R665.md) · [record-level census](report.json)

Among 132 covered ranking misses, the number reachable by reordering a bank is the number whose last required predicate fits in the bank **and** whose predicted count equals the target count. Necessity follows from set membership and cardinality. Sufficiency follows by putting the required predicates first. With a free count, only membership matters. These are oracle feasibility counts.

|Bank|Fixed count|Fixed count, one swap|Free count|
|---:|---:|---:|---:|
|8|34|33|74|
|16|43|37|103|
|32|49|40|113|
|217|54|43|132|

FAIL against the 66-repair threshold. Even a perfect full-bank reranker cannot repair the 78 overlapping count mistakes. The 51 pure count misses from R660 are additional. The out-of-vocabulary sentinel in the raw data is 218.

## R666 — Can we retrieve count and content together?

[Protocol](../../research/R666.md) · [predictions](../r666/run.json) · [audit](../r666/report.json)

Exact recovery among 335 familiar and 200 novel combinations was 268 and 54 for the R660 prefix model. Nearest example, lexical set ridge and fused set ridge recovered 108, 142 and 149 familiar cases respectively. All three must miss every novel combination because they select one of 1,342 training sets. Lexical set ridge gained 13 and lost 193 against prefixes, −33.64 points (95% paired subject interval −38.92 to −28.28), FAIL. The restriction alone cannot explain the loss on familiar sets. No conclusion about all joint decoders follows.

## R667 — Keep combinatorial outputs, vary the graph

[Protocol](../../research/R667.md) · [predictions and cost segments](../r667/run.json) · [audit](../r667/report.json)

|Candidate membership decoder|Exact|Repairs vs R660|Regressions|Changed count|
|---|---:|---:|---:|---:|
|No graph|307|20|35|148|
|Label co-occurrence|310|22|34|147|
|Co-occurrence plus MiniLM prototypes|308|21|35|153|
|Shuffled dense rows, 66701|306|19|35|150|
|66702|308|19|33|146|
|66703|302|19|39|157|

All H1 contrasts are UNCERTAIN. Co-occurrence vs no graph gave +0.56 points [−0.76, +1.96], aligned dense vs co-occurrence −0.37 [−1.77, +1.05], aligned vs shuffle mean +0.50 [−0.66, +1.67]. Paired subject bootstrap, 10,000 draws, simultaneous adjustment as registered. All fall short of 322 observed prefix successes. Offline feature construction across six partitions took 0.083 s for co-occurrence and another 0.180 s for aligned dense features, excluding prior embedding and lexical acquisition. Dense embeddings come from training sentences only. No generative model, H2/H3 serving evaluation or lifetime cost comparison here. No new teacher advantages established.

Keep the R660 baseline. Next test a learned choice between the original prefix and an alternative subset using out-of-fold exact-set supervision, with a separate evaluation source and a fixed no-change option. The graph head optimizes marginal membership, so a replacement policy must account for damage to correct sets.

## Reproduction

Follow [R660–664](../r660/README.md) for the environment, license, private cache and cross-fit file. CPU 2, same uncontrolled clock, single thread, float64 solves. R666 times cover solve and projection only. R667 fit times include prediction. Outputs are created in fresh locations. For lexical-only runs append --lexical-only to r666.py and --no-dense to r667.py. The latter reproduced both graph-free and co-occurrence predictions exactly.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir "$D/666" "$D/667"
taskset -c 2 python scripts/r666.py "$D/cache" "$D/666/run.json"
python scripts/check_r666.py "$D/666"
taskset -c 2 python scripts/r667.py "$D/cache" "$D/private.npz" "$D/667/run.json"
python scripts/check_r667.py "$D/667"
# Offline archive checks
python -S scripts/r665.py results/r665/report.json
python scripts/check_r666.py results/r666
python scripts/check_r667.py results/r667
```
