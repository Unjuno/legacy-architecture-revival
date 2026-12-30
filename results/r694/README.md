# R694–695 | Does a learned shortlist replace a guaranteed one?

[R694 design](../../research/R694.md) · [audit](report.json) · [R695 diagnostic](../../research/R695.md) · [ablation](../r695/report.json)

R693 assumed a shortlist containing the answer. Here the R595 executor generates weak observations for a synthetic single collision rule with one common output label. A learned scorer emits a pair by ranking all 15 legal pairs. The ten mixed pairs supply training examples. The five same-shape pairs are held out. There is one held-out structural family. Repeated tasks vary observations and noise, not the number of independent families. This experiment does not measure historical FAUSTUS semantics.

|Method|Direct exact|Top two / one check|Top four coverage|Median build µs|
|---|---:|---:|---:|---:|
|Random|181|338|656|1.58|
|Observed matches|1709|2130|2377|27.12|
|Learned logistic|1665|2059|2351|250.31|

Counts out of 2500. Each proposal is an executable one-rule knowledge base. Each of the 15 disjoint two-marker probes was evaluated with the fixed executor for direct and selected masks (pair IDs). Only the correct rule has the correct firing pattern. One perfect check accepts the first candidate or falls back to the second. Thus every remaining error is a shortlist miss. No model calls are required downstream. Ranking enumerates the grammar even in the learned arm. This is constrained structure prediction, not unrestricted program synthesis.

H08 and H09 FAIL. Learned top-two deficits were 13, 11, 8, 20 and 19 cases per 500. Match ranking is a strong control because independent symmetric label errors make likelihood monotone in agreement. Build times are medians of seed medians including one check and compilation. Random uses a precomputed common permutation. With training and training synthesis amortized over 100 uses, match time divided by learned time was 0.014–0.022. Library dispatch and small banks affect this result. No peak RAM or neural inference comparison.

## Why ranking changed

R695 PASS for the restricted scorer. Refitting reproduced every original top-four list. Decomposing the original logit gives a positive coefficient on matches (1.83–1.94) and a smaller positive coefficient on candidate firing count (0.085–0.154). Other terms are constant across candidates within a task. Even eight extra firings cannot outweigh one additional match. The learned feature therefore changes tie decisions. Mixed pairs and self-pairs have different firing requirements. Removing the firing term and using the common tie priority reproduced all 2500 match shortlists. A one-feature learned score also recovered them. This post-hoc diagnostic restores the classical result without exceeding it.

Use agreement for these observations. Next test asymmetric missed firings versus false alarms with independent held-out observation streams and an explicit likelihood control. The present synthetic noise is favorable to raw matches.

## Reproduction

Python 3.12.14, scikit-learn 1.8.0, NumPy, CPU 2, float64, single thread, one task at a time. Seeds 69401–5 with separate evaluation streams. The R695 diagnostic reads the published tapes. No weights, API or GPU needed.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r694.py "$D"
python -S scripts/check_r694.py "$D"
python -S scripts/check_r694.py results/r694
taskset -c 2 python scripts/r695.py results/r695/report.json
```
