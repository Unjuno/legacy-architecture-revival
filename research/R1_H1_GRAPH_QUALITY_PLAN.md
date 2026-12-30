# R1 H1 confirmation plan: graph quality intervention

Status: **exploratory plan written before evaluation but not committed until the result commit; therefore not an independently auditable preregistration**. Seeds 404/505/606 are treated as exploratory, and the mechanical decision threshold is reported descriptively only. Earlier runs at seeds 101/202/303 are also exploratory.

## H — falsifiable hypothesis

With the Figure 8 nine-state recognizer and Table 3 proposer held fixed, a complete synthetic semantic graph representation yields better exact Double Elaboration candidate detection than a systematically degraded graph representation on the same generated queries.

This is a narrow synthetic H1 test. It does not test learned representations, text parsing, real knowledge extraction, H2 deployment efficiency, H3 advantage over a lightweight model, or historical failure causation.

## T — minimum test

- Generator: `experiments/faustus_minimal/representation_intervention.py`.
- Confirmatory generation seeds: **404, 505, 606** only; 100 queries per seed, 50 positive / 50 negative, with paired predictions on complete and degraded graphs.
- Positive: two origin markers each reach the target through the Table 2 Elaboration path.
- Negative: either Elaboration+Ref collide (not Double Elaboration), or two Elaboration paths terminate at distinct targets.
- Complete representation: all generated edges.
- Degraded representation: independently drop each edge with probability .25; among surviving edges, independently relabel with probability .15; add 2 random primitive-link distractors per query. Same fixed DFA, collision proposer, and no parameter tuning for both groups.
- Run command: `python experiments/faustus_minimal/representation_intervention.py --out results/faustus_representation_pilot/confirm_20261203 --seeds 404 505 606`.
- Retain per-query predictions, edge precision/recall, per-seed metrics, and paired uncertainty interval.

## D — decision rule

Synthetic H1 screening is **PASS** only if (a) complete-graph accuracy exceeds degraded-graph accuracy by at least 10 percentage points for each of the three seeds, and (b) a paired query bootstrap 95% interval for the pooled accuracy difference has lower bound above zero. It is **FAIL** if the interval's upper bound is at or below zero. Otherwise it is **UNCERTAIN**. Even a PASS applies only to this synthetic representation intervention.

## C — competing explanations

The task generator gives the complete graph oracle access to all required facts; the intervention may be unusually severe and task-aligned. Negative queries and relation patterns are hand-designed. The degraded representation may lose a critical path edge, and random distractors may have different complexity than realistic extractor errors. A performance change could reflect simple information deletion rather than a more capable learned representation.

## U — uncertainty and safeguards

Use paired questions and report seed-level variation. The bootstrap estimates query-sampling uncertainty conditional on these generated graphs and is not a substitute for broad generator or real-data generalization. No thresholds or corruption rates may be tuned on these confirmatory seeds. If generator, corruption process, or target metric changes, this confirmation is invalidated and a new plan/run is required.
