# R9 bAbI Task 17 — frozen official-test result

**Status: H1 FAIL under its registered adequacy gate; H2 FAIL; H3 NOT_TESTED.** The independent archive audit passes. This narrow generated-paraphrase experiment does not establish why a historical architecture failed, and does not close the overall research goal.

## Question and protocol

This is the one official-test evaluation registered in [`research/R9_BABI_TASK17_RELATION_REPRESENTATION_PLAN.md`](../../../research/R9_BABI_TASK17_RELATION_REPRESENTATION_PLAN.md). It uses licensed bAbI v1.2 English Task 17 and four deterministic cue-only paraphrases. A is an exact canonical cue parser; B is a frozen DistilBERT encoder with a train-fitted linear four-relation classifier; C compiles B's predictions to a finite exact phrase table; O receives gold relations and is diagnostic only. Each route uses the same signed displacement graph reasoner. The encoder is part of B's runtime path.

- **H:** H1 tests whether learned relation representation improves fixed-reasoner accuracy on paraphrases while meeting its preregistered adequacy floor. H2 tests B-to-C accuracy equivalence and complete-path efficiency. H3 is not tested.
- **T:** Fit on the complete 125-story canonical train split; score the untouched official test once, with canonical and deterministic paraphrased fact cues. Three classifier seeds (17, 23, 41); fixed query semantics; 10,000 hierarchical seed/story bootstrap draws.
- **D:** H1 requires B−A ≥10 percentage points, lower 95% CI >0 and B accuracy ≥0.95; FAIL if gain CI upper bound ≤0 or B <0.85. H2 requires C within 1 pp of B, its equivalence interval within the registered margin, ≥2× B/C complete-path latency ratio and both memory gates.
- **C:** The exact-cue A baseline is deliberately strong on canonical input; B may benefit from generic lexical exposure in pretraining; C covers only the finite cue list. Repeated questions are clustered by source story for uncertainty.
- **U:** Generated toy language, 125 train stories, four relations, one frozen encoder and a fixed paraphrase family; no claim about open-domain text, energy, broad scalability, or historical cause. H3 and a comparable neural baseline remain untested.

## Results

The archive contains 1,500 fact rows and 24,000 query rows (three seeds, official test stories, canonical and paraphrase conditions). Independent verifier attempt 3 recomputed all predictions, graph answers, metrics, uncertainty analyses and hashes with **zero errors**. Attempts 1–4, including verifier-only defects/corrections and the additive post-run protocol deviation, remain recorded in `verification_attempts.jsonl`.

| Condition | A exact cues | B frozen encoder | C compiled table | O gold diagnostic |
|---|---:|---:|---:|---:|
| Canonical query accuracy | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| Paraphrase query accuracy | 0.4800 | 0.6503 | 0.6310 | 1.0000 |
| Paraphrase relation macro-F1 | 0.0000 | 0.4857 | 0.3689 | 1.0000 |

For H1, B−A on paraphrase query accuracy is **+17.03 pp** (hierarchical bootstrap 95% CI **+13.27 to +20.83 pp**). The improvement is positive, but B accuracy is only 0.6503, below even the registered 0.85 failure floor; therefore H1 is **FAIL for this setup**, not a pass and not a universal refutation of representation improvement.

For H2, B−C is **+1.93 pp** (95% CI **−2.20 to +6.13 pp**), exceeding the 1 pp point-gap limit; H2 therefore **FAILS** its accuracy condition. B/C median story latency ratio is **2,758×** (story bootstrap 95% CI **2,616–2,781×**) on this host and frozen Python/CPU route. It is descriptive, host/backend-specific latency evidence only, and cannot override the quality failure.

The registered process peak-RSS gate is **NOT_VALIDLY_MEASURED**: archived A/B/C probes all report the same 714,812 KiB despite distinct route requirements, so route-specific memory was not established. The precise cause of the identical values is unresolved; do not attribute it to inheritance as a verified fact. `runtime_probes.json` also reports B's snapshot byte count, which includes files beyond the precise runtime weight set; it is an overinclusive cache-size diagnostic, not a fair deployed-model-size comparison. Consequently no H2 memory pass is claimed.

## Reproduction and artifacts

Frozen source commit: `08455e8f1d0e65bcd3c33495d15bd02b241dc15c`. The official test was accessed only by the frozen runner after that commit. The frozen run command was:

```bash
/tmp/legacy-r9-venv/bin/python experiments/babi_task17/run.py \
  --run results/babi_task17_r9_20261204_r3 \
  --commit 08455e8f1d0e65bcd3c33495d15bd02b241dc15c
python scripts/verify_babi_task17_r9.py --run results/babi_task17_r9_20261204_r3
```

The archive retains raw predictions, queries, fitted heads, split, training records, environment, timing probes, verifier outputs and failed verification attempts. `SHA256SUMS` covers the runner outputs; `ANALYSIS_SHA256SUMS` covers the report and verifier/analysis files. Do not rerun, tune on, or use this closed test split for candidate selection.

## Interpretation and next work

This confirms only that a frozen pretrained representation improves over a deliberately narrow exact-cue parser on this fixed paraphrase family; adequacy remains poor, and compilation loses more than the allowed accuracy margin. It says nothing about H3 or the cause of historical underperformance. A later attempted RSS diagnostic improperly reread the closed test; it is rejected and documented in [`POST_RUN_PROTOCOL_DEVIATION.md`](POST_RUN_PROTOCOL_DEVIATION.md). The accepted frozen r3 predictions/results are unchanged. The test is permanently closed and contaminated for any further use. Next pursue a distinct task/representation candidate with a suitable frozen protocol and adequate teacher, while maintaining separate H1/H2/H3 gates. Overall research goal remains active.
