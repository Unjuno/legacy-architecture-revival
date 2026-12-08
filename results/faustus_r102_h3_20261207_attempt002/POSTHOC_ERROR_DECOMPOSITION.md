# R102 attempt 002 post hoc error decomposition

**Status: development-only descriptive analysis; confirmation not read.** This analysis was run after the frozen development gate failed. It changes no threshold, model, gate, or decision; it does not select a candidate. It is exploratory evidence for designing a separate fresh attempt, not a preregistered H_aux result, cause estimate, or historical explanation.

## Procedure and scope

The script `scripts/analyze_r102_attempt002_dev_errors.py` aggregates the saved E/P `dev_metrics` counts by property, registered depth, and graph cell. Pooled precision/recall/F1 are computed from the summed TP/FP/FN across five seeds and four development cells. False positives per marker-graph case divide total FP by the corresponding number of evaluated marker sets. The seed dispersion is the sample SD of each seed's unweighted mean of four cell micro-F1 values. These are descriptive aggregations; no intervals or inferential tests were preregistered for this post hoc analysis.

## Findings

The error profile combines high recall with poor precision. At K=8, pooled recall is 0.773 for Elaboration, 0.863 Ref, 0.721 Filler, 0.831 View, and 0.838 Constraint in E; P is similar for Elaboration/View but lower on Ref, Filler, and Constraint. Precision ranges from 0.224–0.614 across E properties and 0.222–0.606 for P. Filler is the weakest property by F1 in both arms (0.342 E, 0.334 P). At K=16, recall rises for Ref/Filler/Constraint in both arms, while precision remains low (0.227–0.628); Filler remains weakest (F1 0.366 E, 0.351 P).

False-positive volume tracks high-degree graph cells strongly. E produces 169–175 FP per marker-graph case in the 256-node/degree-8 cell and 563–594 in the 800-node/degree-8 cell; P produces 159–174 and 543–620, respectively. The degree-2 cells have about 3–6 FP per case, but their micro-F1 remains around 0.44–0.50. Thus high-degree false-positive expansion is a prominent failure mode, but it is not a complete explanation: low-degree accuracy is still far below the gate, and exact-set accuracy is effectively zero across all cells.

The per-seed SD of mean four-cell micro-F1 is 0.027–0.041 across arm/depth combinations. This shows nontrivial seed variation, but does not account for the large gap to the registered gate. P has no consistent advantage over E in the property/cell decomposition. These pooled values use a different weighting from the registered macro-cell screen; the report's gate values remain the authoritative decision statistic.

## Interpretation and competing explanations

The data are consistent with over-expansion of accepted rows on dense graphs and imperfect property discrimination, especially for Filler. They do not identify whether the cause is recurrent aggregation, graph size/depth, positive-class weighting, threshold estimation, supervision, finite training, target density, or interactions among them. Since property thresholds and checkpoints were selected on these same development graphs, these patterns may not generalize to fresh clusters. The broad seed and cell ranges also caution against treating the pooled profile as a stable population estimate.

If a new R102-family study is justified, preregister a fresh factorial diagnosis that separately manipulates graph degree/size, class weighting or calibration, and message-depth/supervision while retaining an adequate exact-set target and a competent simple baseline. Do not tune this failed attempt against its opened development set. This line remains synthetic and separate from R75/R83 semantic H1, H2 transfer, confirmatory H3, and historical-cause claims.

## Reproduction

From repository root, run:

```sh
python -m scripts.analyze_r102_attempt002_dev_errors
```

The script writes `POSTHOC_ERROR_DECOMPOSITION.json` beside this report. The original `models/development_screen.json`, thresholds, checkpoints, and confirmation guard are unchanged.
