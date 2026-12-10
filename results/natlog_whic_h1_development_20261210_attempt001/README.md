# WHiC H1 development fit attempt001

Date: 2026-12-10. Status: **EXPLORATORY DEVELOPMENT SCREEN; NO H1 PASS/FAIL.** The development-fit gate passed, but no registered H1 quality criterion was evaluated. The A vs B/C comparison changes both provider and classifier mechanism, so it does not hold the classical execution mechanism fixed as H1 requires. Also, although the preregistration text was drafted before this fit, neither it nor the runner was committed/hash-frozen before execution; this attempt is retrospective exploratory evidence, not a strictly preregistered confirmation. Exploratory train/dev only. Official test was neither fetched nor read.

## Procedure and reproduction

The fit broadly follows [the preregistration](../../../research/NATLOG_WHIC_H1_FIT_PREREGISTRATION_001_20261210.md). It uses WHiC source commit `d3847c4009874017b39680d942755ebfcd0f6965`, removes the one unordered target-pair group crossing train/dev (six rows per split), then applies the frozen unique surface/lemma locator. Of 15,623 train and 1,684 dev parser-locatable rows, the additional common POS gate retains 15,002 train and 1,631 dev noun/noun rows. The latter counts were measured in this run; eligible labels were train 11,485 negative / 3,517 positive and dev 1,358 / 273. A/B/C were evaluated on the identical noun-gated rows. Model fitting used train only.

- A: WordNet 3.0 noun graph, all-senses conservative relation collapsed to the registered WHiC binary mapping.
- B: frozen MiniLM target vectors (768 ordered pair features) plus five SAGA logistic heads.
- C: train-fitted target-marked unigram/bigram TF-IDF plus five SAGA logistic heads.
- Seeds: 7301–7305; all ten heads converged, without warnings. Maximum iterations used: B 148, C 60.
- Device CPU, FP32, 5 intra-op threads, one inter-op thread. Whole run 182.30 s; peak RSS 770,204 KiB. This includes parsing, local model load, feature/vocabulary generation, fitting and dev evaluation, but is not an inference timing comparison.
- Independent replay recomputed all per-seed and A metrics, means, paired cluster bootstrap, prediction hash and local artifact hashes: **16/16 matched**. The row-wise file, feature cache and fitted models are retained only in `/tmp/legacy-whic-train-dev/fit_attempt001/` and are not in Git.

Reproduce after placing the already-pinned authorized train/dev and local assets at their preregistered paths:

```bash
PYTHONPATH=/tmp/legacy-natlog-spacy38/lib/python3.12/site-packages python experiments/natlog_h1/run_whic_development_fit.py
PYTHONPATH=/tmp/legacy-natlog-spacy38/lib/python3.12/site-packages python experiments/natlog_h1/verify_whic_development_fit.py
```

The runner checks file sizes, Git blob IDs, SHA-256 hashes, MiniLM weight hash, and WordNet noun database hashes. It fails if the output directory already exists. No test split path is present in the runner.

## Fixed-threshold dev results

| Route | Accuracy | Balanced accuracy | Macro-F1 | Class behavior |
|---|---:|---:|---:|---|
| A static WordNet | 33.54% | 58.92% | 33.53% | predicts positive 1,341/1,631; errors are concentrated in negative class |
| B MiniLM + logistic (five-seed mean) | 80.13% | 52.95% | 52.82% | predicts positive 117/1,631; positive recall 12.09% |
| C TF-IDF + logistic (five-seed mean) | 83.32% | 50.18% | 45.81% | predicts positive only 1/1,631; positive recall 0.37% |

B minus C seed7301 accuracy paired case-cluster bootstrap (2,000 draws, unordered case-folded target pair; descriptive only): −3.18 percentage points; percentile 95% interval [−5.24, −1.44]. This describes one fitted setup and does not justify choosing C: its majority-class behavior makes accuracy misleading. All B seeds and all C seeds had identical dev decisions; coefficient hashes differed across seeds.

## Interpretation and limits

This is a **development screening result**, not an H1 test and not confirmatory evidence. The labels are automatically derived from WordNet examples, class balance after noun gating is 83.3% negative, and there is no manual semantic audit. High accuracy for B/C is largely compatible with negative-class prediction and does not establish useful lexical entailment. A's direct resource mapping has weak accuracy and heavy positive bias under the registered binary collapse. The parser-based target selection was itself chosen using train/dev aggregate coverage, so the exercise is exploratory. H2 and H3 are not tested; no efficient end-to-end NatLog system, full path latency advantage, independent semantic ground truth, test generalization, DINO/FAUSTUS result, or historical-cause conclusion follows.

The gate is **PASS_DEVELOPMENT_FIT_GATE** only: exact source/resource binding, positive noun-gated splits with both labels, ten converged heads, distinct coefficients within each arm, fixed dev metrics, independent replay, and run under 3,600 seconds. The WHiC H1 decision is **NOT_RUN**: the execution mechanism was not held fixed and no H1 quality threshold was registered. The distinct WiC H1 test in the project is a `FAIL` (see the linked WiC result). The development-fit mechanics gate is PASS only. The frozen-code replay at [attempt003](../natlog_whic_h1_replay_20261210_attempt003/README.md) reproduced predictions and metrics exactly, but does not make the first run preregistered. Any later H1 experiment must hold the classical execution mechanism fixed while changing only the representation, and use an appropriate quality gate. Test remains sealed. Overall research objective remains **ACTIVE / NOT COMPLETE**.
