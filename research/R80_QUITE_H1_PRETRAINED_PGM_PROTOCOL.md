# R80 QUITE H1: pretrained representation with fixed probabilistic inference

Status: **PREREGISTERED / NOT_RUN.** R78 and R79 passed train-only schema checks. This is the first predictive QUITE study; it tests H1 only. H2 transfer and H3 executor comparisons remain separate future studies.

## Question and source boundary

QUITE pairs natural-language probabilistic premises and evidence/query statements with ProbLog programs and posterior answers. Its authors report that a fine-tuned LLM semantic parser followed by ProbLog outperforms direct text prediction on their task, and their oracle-parser analysis identifies premise parsing as a major error source (Schrader et al., 2024, §§3.3, 4.2, 5.5; DOI `10.18653/v1/2024.emnlp-main.153`, arXiv `2410.10449`). The pinned official README declares the corpus CC BY 4.0; the separately referenced corpus-license file is absent from that commit. Preserve attribution. Do not import the official AGPL reader.

Use only numeric-probability premises. Fit groups are official-train source networks ALARM, ASIA, CHILD, INSURANCE and MUNIN (R56; 430 numeric premises and 153 QE records). HAILFINDER official-train rows are the single development source network (125 premise rows, 62 QE records, including two undefined-posterior QEs and 60 numeric-answerable QEs). The R56 train-only audit identified exactly those two undefined cases by full-network ProbLog replay; exclude them from numeric accuracy and report them separately. Never coerce their invalid sentinel to a probability.

Confirmation, if authorized by the frozen development gate, uses **only official-test subnetworks of source networks not present in R80 fit or development**: CANCER, DIABETES, HEPAR2, PHYTOPHTHORA and WIN95PTS. The metadata-only R50 audit confirms these source groups are distinct from the fit groups and HAILFINDER. No official-test payload has been requested. Exclude all other test groups, including any whose source network appeared in fit/development or whose payload was previously opened in QUITE diagnostics. Fetch the five eligible groups once only after the scorer, models, and complete input/output route are committed.

## Separate hypotheses and groups

- **H1:** With the ProbLog 2.3.0 parser/inference engine, program assembler, tolerance, and answer decoder fixed, fine-tuning the pretrained FLAN-T5-small representation on official-train text/program pairs yields better posterior-answer accuracy on unseen source networks than the same T5-small architecture initialized randomly and trained on the identical pairs.
- **H2:** **NOT_TESTED.** Both R80 routes retain an attention-based T5 parser at inference. No attention-free transfer or lifecycle efficiency claim is authorized.
- **H3:** **NOT_TESTED.** R80 does not compare ProbLog inference with a neural executor.

| Group | Representation / parser | Inference mechanism | Role |
|---|---|---|---|
| A | T5-small encoder-decoder, random initialization, trained on fit-group pairs | Fixed ProbLog 2.3.0 | Same-capacity learned baseline |
| B | `google/flan-t5-small`, revision `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`, fine-tuned on the same pairs | Fixed ProbLog 2.3.0 | Modern pretrained representation |
| O | Gold ProbLog premise and QE blocks | Fixed ProbLog 2.3.0 | Diagnostic ceiling only |

A and B use the same config/tokenizer, training pairs, seeds `{17,23,41}`, batch size, optimizer, epoch count, decoding, and output parser; the only intended intervention is pretrained parameter initialization. Use the pinned revision's tokenizer and `transformers==4.46.3`, PyTorch CPU 2.6.0, `tokenizers==0.20.3`, `sentencepiece==0.2.0`, and `problog==2.3.0`. The pinned model card declares Apache-2.0. Record exact model-file and dependency hashes in the run manifest. No external API, paid service, GPU, or remote inference.

Training pairs: each fit-group numeric premise's natural-language `content` paired with its positionally aligned ProbLog premise block; each QE's evidence strings plus query string paired with its aligned ProbLog QE block. Join by registered source order; fail closed on any missing/duplicate or count mismatch. Do not train on answer values. Include no WEP or additional silver QE rows. Fit all three seeds on the complete five-network fit groups for five fixed epochs with AdamW, learning rate `5e-5`, weight decay `0.01`, batch size 4, gradient accumulation 1, linear 10% warmup, source max length 384, target max length 256, gradient norm cap 1.0, greedy decoding (`num_beams=1`), and deterministic inference. No HAILFINDER selection, refit, threshold change, or early stopping.

For each held-out subnetwork, assemble each predicted premise program with each predicted QE block and run the same pinned ProbLog engine. Report exact program syntax/solver validity, premise-program exact match, QE-program exact match, query answer accuracy at absolute error `≤1e-4`, RMSE, invalid outputs, and undefined-posterior counts. O must reproduce every valid gold answer within `1e-4` before any learned-route result is interpreted.

## H/T/D/C/U and decision rules

- **H:** Pretraining gives a useful representation advantage for text-to-ProbLog semantic parsing while leaving the classical probabilistic inference mechanism fixed.
- **T:** Freeze and commit the data generator, train/dev runners, independent model/program replay, decoder/parser, and analysis before loading HAILFINDER rows for scoring. Fit A and B on the same official-train fit groups; run the three fixed seeds; score HAILFINDER once; run O as a diagnostic. If development gates pass, commit the five-source-network official-test allowlist, input digests, and test scorer before requesting any of its files; score once.
- **D / development continuation gate:** O must answer all numeric HAILFINDER QEs within `1e-4`; all three B seeds must produce parseable/solver-valid programs on ≥95% of answerable QEs; mean B answer accuracy must be ≥0.50 and exceed A by ≥5 percentage points. Otherwise H1 confirmation is `NOT_RUN` and R80 is `FAIL_ADEQUACY` for this candidate, not an architecture-wide rejection. The relative gain is a continuation gate only; it is not a significance test.
- **D / confirmation H1:** `PASS` only if O remains exact, B mean answer accuracy is ≥0.50, B−A is ≥5 pp, and the 95% hierarchical paired bootstrap interval for B−A excludes zero. Bootstrap 10,000 times with fixed seed `20261206`, resampling source networks, then subnetworks within network, then QE records within subnetwork. Report all 5 network scores and all 3 seed scores. With only five confirmatory source networks, intervals are low-resolution; if the interval or a gate is inconclusive, record `UNCERTAIN`, not PASS.
- **C:** Pretraining exposure to public benchmark-related text cannot be ruled out; the T5 architecture may have useful prior task knowledge. Model generation can output invalid ProbLog. QUITE has a source-network split discrepancy; R80's frozen split avoids overlap by source network but is small. Numeric program execution can be exact while natural text/program alignment is wrong if the source targets are faulty.
- **U:** One English dataset, five fit networks, one development network, five confirmation networks, model pretraining contamination, and limited network-level uncertainty. No WEP uncertainty, natural-language external transfer, attention-free serving, energy, H2, H3, or historical-cause claim.

## Costs and reproducibility

Record complete raw-text-to-answer latency for A/B, including tokenization, T5 decoding, ProbLog program validation, program assembly, ProbLog execution and answer extraction; record gold O from parsed source blocks through the same solver. Use batch one and one CPU thread for per-query timing, and separately report fit time, model-loading/startup, source-network compilation, model bytes, compiled ProbLog bytes, isolated peak RSS, throughput, and the number of QE requests needed to amortize one-time parsing. These are descriptive R80 costs because H1 does not claim efficiency. Record CPU model, affinity, governor/clock availability, backend, precision, dependency versions, model revisions/hashes, seeds, split/source hashes, and raw latency samples. No benchmark claims across different hardware/backends.

Preserve all initial failures and outputs; do not overwrite R78/R79 or any official test result. Save raw predictions, per-route solver errors, source/program hashes, model artifacts or deterministic reconstruction recipe, bootstrap draws, and an independent replay that recomputes generation, model loading, programs, answers and metrics. The report must retain H1, H2, and H3 status separately. A completed R80 cycle does not complete the overall research goal.
