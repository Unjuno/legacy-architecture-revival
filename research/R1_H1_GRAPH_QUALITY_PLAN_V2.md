# R1 H1 confirmation protocol V2: graph-quality intervention

Status: **preregistered in its own commit before evaluation**. The earlier 101/202/303 and 404/505/606 runs are exploratory and excluded. Do not alter this file after evaluation; amendments require a new version and new seeds.

## H — hypothesis

With the Figure 8 nine-state recognizer and Table 3 proposer fixed, complete synthetic semantic graphs produce higher exact Double Elaboration candidate-detection accuracy than degraded graphs on paired generated queries.

Scope is limited to this synthetic representation intervention. It does not test a learned extractor, language parsing, H2, H3, or historical causation.

## T — procedure

Run exactly:

```bash
python experiments/faustus_minimal/representation_intervention.py --out results/faustus_representation_pilot/confirm_v2_20261203 --seeds 707 808 909
```

This produces 100 queries per seed (50 positive/50 negative), with paired evaluation under the complete graph and degraded version of the same graph. Degradation is fixed in code: independently drop each edge with probability .25, independently relabel each surviving edge with probability .15, then add two random distractor edges per query. No tuning or seed replacement. The same DFA and collision proposer run for both representations.

## D — decision rule

PASS only if complete-graph accuracy is at least 10 percentage points higher for each seed and the paired query-bootstrap 95% CI (10,000 replicates; bootstrap seed 20261203, code-defined) has lower bound above zero. FAIL if the interval upper bound is at or below zero. Otherwise UNCERTAIN. Report accuracy, positive recall, negative specificity, edge precision/recall, per-seed results, paired interval, and all per-query predictions.

## C — alternatives

The complete graph is an oracle with task-required facts; the corruption is synthetic and may be harsher or more task-aligned than realistic extraction errors. This may measure information deletion more than representation learning. Negative construction and path shapes are generated, so conclusions may not transfer beyond the generator.

## U — uncertainty

The query bootstrap is conditional on three seeds and this generator. Three seeds offer limited generator-level uncertainty. This experiment cannot demonstrate semantic extraction, natural-language reasoning, deployment efficiency, or comparison to a learned or conventional lightweight model.
