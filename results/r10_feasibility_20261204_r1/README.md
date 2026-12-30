# R10 fresh path-finding relation representation — validation feasibility

**Status: `VALIDATION_CANDIDATE_FAIL`; no R10 test stories generated or evaluated.** Independent output audit passes with zero errors. H1 confirmatory = NOT_RUN; H2 confirmatory = NOT_RUN; H3 = NOT_TESTED. This report covers only project-generated synthetic worlds and does not claim an official bAbI result.

## Question and H/T/D/C/U

- **H:** The registered [`R10 protocol`](../../research/R10_TASK19_GENERATED_H1_H2_PLAN.md) asks whether canonical-only relation-head training improves a fixed path-search executor on held-out relation paraphrases (H1), and whether compiling predictions into a cue table preserves accuracy while reducing complete-path cost (H2).
- **T:** Generate 1,000 canonical-only train stories (4,514 facts) and 500 validation stories with paraphrase templates P1–P4 (2,246 facts). Each validation story has all ordered distinct location-pair queries; 12,460 questions per seed. Train a frozen DistilBERT first-token representation plus a four-way linear direction head on canonical facts only, seeds 17/23/41. A is exact canonical parsing, C compiles B outputs on the preregistered cue inventory, and O receives gold relations. Every route uses the same fixed graph path search.
- **D:** Before any test generation, the candidate must have B path accuracy ≥0.85 on validation paraphrases and O=1.0. This feasibility threshold is missed, so the frozen stop rule prevents test generation. The registered final H1/H2 criteria therefore remain untested.
- **C:** A intentionally recognizes only canonical cues; the task is project-generated and small. B sees general language pretraining and common spatial phrases; C covers a finite phrase inventory. Entity recognition, question parsing, and graph topology are controlled. The O oracle is diagnostic only.
- **U:** One deterministic synthetic grid-tree generator, six location names, 2–3 edge planted path, two leaf distractors, one CPU backend, one encoder revision and four validation paraphrase templates. No natural text, open vocabulary, energy, H3, or historical-cause inference.

## Generator audit

The independent mechanics archive [`r1`](../r10_generated_mechanics_20261204_r1/README.md) verifies 1,000 train / 500 validation stories, all fact displacements, trees, all ordered query pairs and coordinate-derived gold routes. It records 4,514 train facts, 2,246 validation facts and 37,600 validation queries (25,140 train + 12,460 validation). All generator-audit checks passed. The validation runner independently reloads the pinned model and all three saved heads; it recomputed all 37,380 query outputs with zero mismatches and checked the compiled cue maps.

## Validation result

| Route | Exact path accuracy | Correct / total |
|---|---:|---:|
| A canonical cue parser | 0.0000 | 0 / 37,380 |
| B frozen DistilBERT + linear relation head | 0.4295 | 16,056 / 37,380 |
| C compiled cue table | 0.4277 | 15,986 / 37,380 |
| O gold-edge diagnostic | 1.0000 | 37,380 / 37,380 |

Per-seed B accuracy is 0.4380, 0.4526 and 0.3979. The head reaches 1.000 accuracy on its internal story-grouped canonical training holdout (per-seed best epochs 1–2), but this does not carry over to the paraphrase templates. C is 0.19 pp below pooled B on this screen; runtime, storage and process-memory gates were not measured because the candidate failed the validation quality gate.

### Exploratory validation-only breakdown

This breakdown was computed after the frozen candidate result to diagnose the failure; it was not used for selection, threshold changes or test access.

| Validation template | B exact path accuracy | C exact path accuracy |
|---|---:|---:|
| P1: above/below/right/left | 0.1161 | 0.1161 |
| P2: located north/south/east/west | 0.6848 | 0.8853 |
| P3: situated to the direction of | 0.4204 | 0.3566 |
| P4: lies direction of | 0.5029 | 0.3561 |

The relation-label confusion rows show that the fixed canonical-only head often mapped the paraphrase cues to incorrect cardinal directions, with especially poor P1 extraction. Because path correctness composes every edge, these extraction errors reduce end-to-end path accuracy. O remains at 1.0, so the graph/search oracle and generated answers are internally consistent. This identifies a lexical representation failure for this candidate protocol, not a limit of DistilBERT, path search, or historical systems.

## Decision, files, and reproduction

The preregistered adequacy gate fails (`B=0.4295 < 0.85`); therefore R10 H1 is **NOT_CONFIRMED**, H2 **NOT_RUN** confirmatorily, H3 **NOT_TESTED**, and the test generator was not invoked. Do not tune these validation templates under this run. A follow-up must be a new preregistration with a materially changed training representation (e.g., separately generated relation-template augmentation), a fresh world-seed allocation, and a new held-out template family. This result is not a completed project goal.

Frozen runner commit: `9b7c487b35cb0ce3fe87dca83757b01e9c6756c2`.

```bash
/tmp/legacy-r9-venv/bin/python experiments/babi_task19/r10_feasibility.py \
  --run results/r10_feasibility_20261204_r1 \
  --registered-commit 9b7c487b35cb0ce3fe87dca83757b01e9c6756c2
/tmp/legacy-r9-venv/bin/python scripts/verify_r10_feasibility.py \
  --run results/r10_feasibility_20261204_r1
```

The first launch attempt supplied only the short SHA `9b7c487`; the runner rejected it before opening inputs. That attempt is recorded in `attempts.jsonl`. The successful candidate run's outputs, independent verification, environment, heads, raw relation predictions, raw query predictions, checksums and attempt log are retained. No R10 test content exists.
