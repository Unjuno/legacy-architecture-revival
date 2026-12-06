# Post-hoc error and seed audit: shallow-tree comparison

Status: **descriptive reaggregation only; no model refit, threshold change, or new evaluation** (2026-12-03). Inputs are the checksummed OOF predictions and graph records in the existing R1 relation-task and tree-baseline archives. This analysis does not change the registered H3-synthetic FAIL.

## Label check and target meaning

The independent Table-2 pattern matcher agrees with all 810 generated base-graph labels; the raw relation-task artifact duplicates each base label across oracle and degraded records, hence 1,620/1,620 `independent_gold` fields agree with `gold`. The 810 clean oracle rows also all match their intended class.

For a degraded row, the target is still the latent label of its uncorrupted base graph. It is not a claim that the corrupted graph still contains a valid Table-2 proof. Therefore the classifier score measures recovery of the base relation from a corrupted observation. It is useful for robustness analysis, but the degraded graph's current path evidence and the inherited target label are distinct quantities.

## Where the 60-example tree gain comes from

Across 1,620 out-of-fold rows, depth-3 tree makes 1,416 correct predictions and marker passing 1,356, a net gain of 60 (3.7 pp). Their discordant outcomes are confined to degraded rows:

| Degraded class | Tree correct only | Marker correct only | Tree positive predictions | Marker positive candidates |
|---|---:|---:|---:|---:|
| Positive | 113 | 0 | 119/270 | 6/270 |
| N1 near-miss | 0 | 53 | 53/270 | 0/270 |
| N2 disjoint | 0 | 0 | 0/270 | 0/270 |

Thus the tree's gain is a tradeoff, not a uniform improvement: it recovers 113 latent positive labels where the corrupted graph no longer yields the tested marker candidate, at the cost of 53 false positives on the N1 near-miss class. On degraded positives, tree recall is 44.1% versus marker 2.2%; on degraded N1, tree specificity is 80.4% versus marker 100%. N2 remains 100% correct for both.

The 113 tree-only correct predictions agree with the inherited base-graph label, but they have no corresponding Double-Elaboration candidate in the corrupted graph under the marker engine. They may reflect useful statistical recovery from partial signatures, or generator-specific pattern guessing. The current data cannot separate those explanations. If the intended application requires explicit proof from surviving graph facts, those 113 predictions should not be interpreted as justified inferences. If the graph is a noisy observation of a persistent latent relation, they count as successful recovery under this task's label definition.

## Seed and path-shape sensitivity

Marker-minus-tree accuracy differences by held-out generator seed are −3.7 pp (111), −5.2 pp (222), and −2.2 pp (333); the sign is consistent across all three folds. The folds are not independent training replicates: each training set reuses two seeds, and all train/test splits contain all nine path-shape combinations. Accordingly, this is not evidence of path-shape OOD transfer or broad population uncertainty.

Pooled tree-minus-marker accuracy differences by `(prefix_D, suffix_D)` shape were:

| Prefix D | Suffix D=0 | Suffix D=1 | Suffix D=2 |
|---:|---:|---:|---:|
| 0 | +5.6 pp | +3.9 pp | 0.0 pp |
| 1 | +4.4 pp | −0.6 pp | +3.9 pp |
| 2 | +8.3 pp | +3.3 pp | +4.4 pp |

These are descriptive subsets of the same fixed evaluation set, without separate confidence intervals or multiple-comparison correction. The tree was higher in seven shape strata, tied in one, and lower by 0.6 pp in one; this is not evidence of path-shape OOD transfer.

## Interpretation and next data priority

The H3-synthetic FAIL is supported for the preregistered aggregate accuracy criterion and depth-3 comparator. The error audit narrows its meaning: tree accuracy gains come from latent-label recovery on corrupted positives, partly offset by false positives on a hard near-miss class. The marker mechanism preserves exact candidate conservatism; the tree is more willing to infer a positive from partial features. No universal architecture ranking follows.

Next priority should be an independently sourced, redistribution-compatible relation dataset or a separately authored text-to-graph task with held-out relation compositions and human-/source-verified labels. Keep both evaluation targets explicit: (1) whether a valid inference is supported by the observed graph, and (2) whether the relation in the uncorrupted source is recovered under missing/noisy edges. Avoid further tuning on these same graph templates. CLUTRR remains inadopted because its NC terms and linked artifact provenance do not meet project release requirements.

