# R1 shallow-tree baseline audit

Status: **EXPLORATORY H3-SYNTHETIC SCREEN — FAIL for the marker mechanism on this task** under the frozen accuracy criterion. The full R1 H3 is not settled; this secondary analysis reuses synthetic data whose marker results had already been viewed.

See the frozen [study plan](../../../research/R1_TREE_BASELINE_PLAN.md) and the [post-run audit](../../../research/R1_TREE_BASELINE_AUDIT.md).

## Reproduction

From repository root:

```bash
python experiments/faustus_minimal/tree_baseline_v2.py --out results/faustus_representation_pilot/tree_baseline_v2_reproduction
```

The output directory must not already exist. Input is the fixed relation-task v2 raw file, SHA-256 `b912ac81a7cfbf82dd6674cf9b5f76111c51955ae90303104e7069891da86f10`. Three leave-one-generator-seed-out folds train on 1,080 records and predict 540 test records. Oracle/degraded pairs remain within the same fold. Python 3.12.14, scikit-learn 1.8.0, NumPy version is recorded in `manifest.json`.

The 54 features are graph-only: target reachability and shortest directed distance from each origin; directed-label counts on each shortest untyped path; shared untyped reachable-vertex count and target membership; and incoming/outgoing target-edge counts by label/direction. IDs, graph class, source quality, marker state, Table-2/3 matches, and archived predictions are not model inputs. Fixed models are a depth-1 stump and a depth-3 Gini decision tree, both with `min_samples_leaf=5` and `random_state=20261203`; no tuning or validation selection was performed.

## Results

| System | Out-of-fold accuracy | Paired comparison to depth-3 tree |
|---|---:|---:|
| Marker passing | 83.7% (1,356/1,620) | −3.7 pp (95% CI −4.9 to −2.5 pp) |
| Depth-1 stump | 74.6% (1,208/1,620) | +9.1 pp (95% CI +8.5 to +9.8 pp) marker minus stump |
| Depth-3 tree | 87.4% (1,416/1,620) | Reference |

The depth-3 tree beat marker passing in all three held-out seeds: marker-minus-tree differences were −3.7, −5.2, and −2.2 pp. Under the preregistered rule, H3-synthetic is **FAIL for this specific target-detection task**. The stump was weaker than marker passing; reporting it does not change the primary comparison.

Depth-3-tree accuracy was 100% on oracle rows and 74.8% on degraded rows; marker accuracy was 100% and 67.4%, respectively. The tree improves degraded positive detection but loses some degraded N1 near-miss specificity. This pattern is consistent with the learned feature classifier trading precision across these generated cases; it does not demonstrate general semantic reasoning.

## Resource accounting and limits

The feature pipeline performed a mean 10.21 untyped-BFS outgoing-edge attempts and scanned 11.48 incident edges per example; the tree evaluated a mean 2.93 split nodes. Marker passing expanded 8.29 marker states and attempted 8.84 outgoing-edge transitions per example. These are different operation types, not comparable compute units. No wall time, throughput, peak memory, training time, energy, or end-to-end hardware-matched benchmark was measured. The feature pipeline does nontrivial graph traversals, so tree node count alone is not total inference cost.

This is an exploratory secondary analysis on a small project-authored synthetic generator. All nine path-shape combinations occur in train and test; only generator seed/entity IDs and corruption draws are held out. The decision tree receives 1,080 labeled training records per fold while the marker mechanism is fixed without fitting. The result is task-specific and does not establish broad H3 or computational advantage/disadvantage. H1 learned-representation benefit, H2, real-data validity, and historical failure causes remain untested.

## H/T/D/C/U

- **H:** Fixed marker passing has higher target-detection accuracy than a directly supervised shallow feature tree on this task.
- **T:** Three leave-one-seed-out folds on the same 1,620 raw graph records; depth-1 stump and depth-3 tree; 54 preregistered graph features; paired 10,000-replicate stratified bootstrap (seed 314159).
- **D:** PASS requires marker-minus-depth-3-tree 95% CI lower bound above zero and positive gain in all held-out seeds. It failed: CI is entirely below zero and all three seed differences are negative.
- **C:** The generator is narrow, features may align with its construction, tree training uses labeled data, and only graph inputs are presented. Operation units are incomparable.
- **U:** Three folds, one synthetic generator, no path-shape OOD, and no runtime/memory measurement. H3 failure applies only to this task and comparator.

