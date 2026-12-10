# R11b structured cue H1 feasibility — validation candidate failed

**Status: `VALIDATION_CANDIDATE_FAIL`; no R11b test generated.** O achieves 100%, so the corrected executor and gold-path inputs are consistent. Structured-cue relation training C reaches 69.08% exact path accuracy, below the preregistered 85% candidate gate. Canonical-only learned relation head B reaches 38.69%; A's exact canonical parser reaches 0% on held-out cue families. Independent model/output audit passes with zero errors. H1 confirmatory is **NOT_RUN**; H2 **NOT_RUN**; H3 **NOT_TESTED**.

## H/T/D/C/U

- **H:** Fixed BFS plus structured-cue-trained relation representation C will improve held-out-template path accuracy versus canonical-only learned representation B by ≥10 pp, with a positive story-cluster 95% CI and absolute C ≥0.95. A is a narrow exact canonical parser. This validation cycle only screens adequacy before any confirmatory test.
- **T:** Fresh 200 train stories (seed `2026120406`; 17,910 relation rows including canonical and eight structured renderings) and 400 validation stories (seed `2026120405`; 4,004 relations; 12,286 questions per seed). Three head seeds `{17,23,41}`. No bAbI or R10 records. The R11 r1 validation is excluded.
- **D:** Test-generation gate C≥0.85 and O=1.0. Observed C=0.6908, O=1.0; gate fails, so the test is not generated. Formal H1 result remains NOT_RUN, regardless of diagnostic validation effect.
- **C:** Generated grid tree task with direction-bearing English templates; only one four-way relation head and one synthetic path executor. This tests cue transfer under a limited grammar, not natural-language reasoning. Head holdout is within generated training worlds.
- **U:** 400 generated validation worlds, three fixed model seeds, one CPU backend, pinned encoder and finite vocabulary. No timing/size comparison, no attention-free deployment claim, no H2/H3, and no historical-cause inference.

## Validation-only measurements

| Route | Exact path accuracy | Correct / total |
|---|---:|---:|
| A exact canonical parser | 0.00% | 0 / 36,858 |
| B canonical-only learned relation head | 38.69% | 14,259 / 36,858 |
| C canonical + structured-cue training | 69.08% | 25,463 / 36,858 |
| O gold edges | 100.00% | 36,858 / 36,858 |

Across the 400 story clusters, the registered 10,000-resample percentile bootstrap estimates C−B = +30.40 pp (95% CI +27.92 to +32.89 pp), conditional on the three fitted seeds. Per-seed B accuracies are 41.20%, 33.69%, 41.17%; C accuracies are 67.17%, 68.50%, 71.58%. Internal story holdout relation accuracy is 100% for all six heads (best epoch 1–2). This supports a representation effect on this validation screen, but does not pass the absolute adequacy gate and is not confirmatory H1.

The first R11 run's executor defect is corrected here: a fact “X is north of Y” creates Y→X north and X→Y south. O=100% on every seed, and the independent verifier recomputes all 24,024 validation relation predictions and 147,432 query-route outputs with zero mismatches. The independent mechanics verifier separately passes on all train/validation records. The R11 r1 run remains archived as invalid and was not repaired post hoc for candidate selection.

## Cost and reproduction

The frozen DistilBERT revision is `12040accade4e8a0f71eabdb258fecc2e7e948be`, CPU float32, one thread. Encoding the 17,910 train plus 4,004 validation relation rows took 347.74 seconds; peak RSS was 2,209,192 KiB. Head-fit time was <2 seconds per seed/group. These are offline feature/training costs, not complete-path inference costs. The train size was reduced before this run because the invalid R11 r1 encoding required 1,640 CPU seconds for 1,200 stories.

```bash
/tmp/legacy-r9-venv/bin/python experiments/path_cue_h1/r11b_feasibility.py \
  --run results/r11_feasibility_20261204_r2 \
  --registered-commit e0deae039d673a6a7c425b936b6405d715dd2a52
/tmp/legacy-r9-venv/bin/python scripts/verify_r11b_feasibility.py \
  --run results/r11_feasibility_20261204_r2
/tmp/legacy-r9-venv/bin/python scripts/analyze_r11b_validation.py \
  --run results/r11_feasibility_20261204_r2
sha256sum -c results/r11_feasibility_20261204_r2/SHA256SUMS
```

Runner-generated raw outputs are covered by `SHA256SUMS`; verifier, bootstrap analysis, README and attempt log are covered by `ANALYSIS_SHA256SUMS`. Preserve the run unchanged. Do not tune these validation templates or generate the R11b test; a new hypothesis needs a new preregistration and fresh validation data.
