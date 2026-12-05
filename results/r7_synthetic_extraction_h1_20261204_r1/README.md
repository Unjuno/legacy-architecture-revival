# R7 H1 candidate feasibility — not a confirmatory result

Status: **H1 NOT_RUN; FLAN-T5-small frozen-prompt feasibility FAIL**. The preregistered test split was generated but never passed to the model, and no test labels or predictions were scored. This archive records generation validation and a validation-only smoke check; it is not evidence against the H1 hypothesis in general.

## What happened

- First input generation stopped before saving rows because unconstrained distractors could create an alternate answer. The failure is preserved at `generation_attempt1/`. The generator was corrected to reject answer-changing distractors and committed in `79509d8` before regeneration.
- Corrected generator produced 1,000 test examples (five seeds × 200) with only held-out template IDs 2–5 and 200 validation examples with train/demo IDs 0–1. Manifest hashes are in `inputs_r2/manifest.json`. A structural audit confirms row counts, hashes, seed set, template partition and at least four distractors per example. The test set remains unscored.
- Pinned `google/flan-t5-small` was installed and run on only three validation examples (20 fact sentences). Its frozen strict-JSON prompt yielded **0/20 valid outputs**. Runtime was 9.69 s / 20 facts (2.06 facts/s) after model load; isolated run peak RSS was 697,233,408 bytes. The model often emitted EOS/empty text under that prompt.
- Four alternate prompt forms were probed on a single validation sentence. Outputs were incomplete, unparseable, or directionally inconsistent. A separately inspected FLAN-T5-base checkpoint (Apache-2.0, 990,345,061 advertised weight bytes, pinned revision in `prompt_probes.json`) also produced unparseable or inconsistent outputs in four validation-only probes. These are format/feasibility observations, not a full candidate-quality estimate.

## Decision and next step

The fixed small-model prompt is disqualified before confirmatory scoring because it cannot meet even the registered 98% output-validity requirement on the initial smoke subset. No prompt was tuned against the generated test split. The H1 experiment is **NOT_RUN**, not FAIL: we did not evaluate a valid representation intervention. Preserve both generated splits; do not score them with a substituted or revised model under this run ID.

Next, audit a relation-extraction-specific, locally runnable teacher with clear weight/data terms and a relation inventory that can map to the four task relations. `Babelscape/rebel-large` is a scientific candidate but its model card declares CC BY-NC-SA 4.0 and its size/runtime and property mapping need review. The ReLiK pipeline advertises Apache-2.0 at its pipeline card, but the referenced reader/index model cards do not state separate licenses; do not select it until those rights and complete inference dependencies are verified. The overall research goal remains active; H1/H2/H3 and historical-cause conclusions are open.

## Reproduction artifacts

- Inputs: `inputs_r2/`; generation command was run after plan/code commit `79509d8`.
- Frozen-prompt smoke output: `validation_smoke3_run/`.
- Validation-only alternative output probes: `prompt_probes.json`.
- Resolved CPU dependency versions: `requirements_resolved.txt`.
- Model weights remain in the executor cache and are not in this repository.

A subsequent REBEL format-only smoke decoded 20 validation sentences in 31.49 s at batch 1 / one CPU thread (0.635 sentences/s), with 1,993,756,672 bytes peak RSS. See `rebel_validation_probe.json` and the exact probe runner `scripts/probe_r7_rebel_validation.py`. Outputs were not converted into a scored graph or compared with gold labels. The naive full-test projection is about 3.1 hours and is not measured.
