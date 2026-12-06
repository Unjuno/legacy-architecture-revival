# R80 attempt 001: completed development screen

**Status: `R80_H1_DEVELOPMENT_SCREEN_COMPLETE; FAIL_ADEQUACY; H1_CONFIRMATION_NOT_RUN`.** All six planned model/seed runs are archived: random-initialized T5-small and pretrained FLAN-T5-small, seeds 17, 23 and 41. The development gate fails and confirmation data were not created or accessed.

## Initial A/random seed17 record

- Fit: 583 examples, 5 epochs, 730 optimizer steps, 1,571.95 seconds training time, CPU one thread.
- Model state: 439,440,896 parameter bytes; SHA-256 in `attempt_manifest.json`. The checkpoint itself is not archived.
- HAILFINDER development: numeric posterior accuracy 0/60; solver-valid 0/60; undefined-posterior correctness 0/2.
- All 62 QE executions failed with `UnmatchedCharacter` in the generated ProbLog, while gold programs reproduced all 60 numeric answers and both inconsistent-evidence cases.
- The committed partial-capable verifier independently replayed all 62 QE programs through ProbLog, matched those counts exactly, and reproduced all gold answers with zero oracle mismatches; its output and SHA are archived.

The saved predictions have 0.0 premise-program, QE-program, and combined exact-match rates. Measured component sums were 231.713 s premise tokenization/generation, 112.261 s QE tokenization/generation, 0.0648 s ProbLog inference, and 344.039 s end-to-end across 62 QEs (including the shared premise parse once). These are CPU one-thread component sums, not a cross-architecture speed benchmark. This seed failure diagnoses that random initialization under this fixed training recipe did not learn a usable parser in the observed run. It cannot establish the three-seed development gate, a general historical failure cause, or a classical mechanism limit. H1/H2/H3 remain unproven. No confirmation or official-test payload was requested.

A posthoc component audit isolates the syntax breakdown: predicted premises combined with gold QE blocks fail on all 62 QEs with `UnmatchedCharacter`; gold premises combined with predicted QE blocks also fail on all 62 (48 `UnmatchedCharacter`, 9 `ParseError`, 5 `UnknownClause`). Both parser components independently make the observed route unusable. This diagnostic does not identify why training failed and was not used to tune the run. See `failure_component_audit.json`.

## Reproduction and limitations

The exact runner, source data hashes, model revision/artifact hash, environment versions, output hashes, fit time and remaining planned runs are in `attempt_manifest.json`. The initial verifier report is `verification_A_random_t5_17.json`; after the seed-aware bootstrap amendment, the partial replay was repeated as `verification_A_random_t5_17_v2.json`. Version 3 additionally computes syntax exact-match rates and solver status counts. The partial route correctly emits no bootstrap or gate. The per-example generated and gold programs are in `predictions_A_random_t5_17.jsonl`; the seed metrics and model-state hash are in `intermediate_A_random_t5_17.json`.

The neural checkpoints were not saved, so reproducing generation requires retraining from the pinned revision, frozen data and committed code. The verifier independently replays answer paths from saved generations, not neural generation. The original process completed A/random seeds 17, 23 and 41, then proceeded to B/pretrained seed 17. All three completed seeds are kept in separate files within this archive, with result and verification hashes listed in `attempt_manifest.json`.

## Second seed update

A/random seed 23 has also completed in the original one-thread process. It independently scored 0/60 numeric answers and 0/60 solver-valid numeric QEs; all 62 predicted programs failed syntax (44 `ParseError`, 18 `UnmatchedCharacter`). Premise exact match, QE exact match, and combined exact match were all 0.0. The independent verifier reproduced these values and all 60 gold numeric answers plus both gold inconsistent-evidence cases. The per-example predictions, fit summary/model-state hash, and verification output are saved alongside seed 17. The original process then continued with seed 41; these first two seeds remain a partial A-only result, not the H1 gate.

Seed 23 component substitution gives the same diagnosis: predicted premises plus gold QE fail all 62 routes (44 `ParseError`, 18 `UnmatchedCharacter`), while gold premises plus predicted QE fail all 62 (54 `UnmatchedCharacter`, 6 `UnknownClause`, 2 `ParseError`). The full generated route yields 44 `ParseError` and 18 `UnmatchedCharacter`. See `failure_component_audit_A_random_t5_23.json`.


## Third seed update

A/random seed 41 completed in the original one-thread process. It scored 0/60 numeric answers, 0/60 solver-valid numeric QEs, and 0/2 undefined cases correctly. The 62 generated answer routes failed ProbLog syntax: 38 `ParseError` and 24 `UnmatchedCharacter`. Exact-match rates for premise programs, QE programs, and all programs were each 0.0. Independent replay reproduced every route and all gold outputs exactly.

The posthoc component substitution again found that each generated component independently breaks all 62 routes: predicted premises with gold QEs yield 38 `ParseError` and 24 `UnmatchedCharacter`; gold premises with predicted QEs yield 46 `UnmatchedCharacter`, 14 `ParseError`, and 2 `UnknownClause`. This localizes the observed failure to both parser outputs, but does not determine why training failed or establish a general architecture limit; it was not used to tune the run. Fit took 1,597.36 s (730 optimizer steps, mean train loss 13.7385); generation over all 187 inputs took 315.87 s and tokenization 0.145 s. The legacy `premise_compile_seconds` field is confirmed against the registered runner source to include premise tokenization plus generation. End-to-end dev query execution was 316.08 s, of which ProbLog inference was 0.0684 s.

Seed 41's prediction, fit summary, independent verifier, component audit, and hashes are archived in this directory. The original process proceeded to B/pretrained seed 17. All three completed runs are A-only diagnostics; the 6-run H1 gate remains incomplete and H1 is NOT_RUN. Confirmation and official test remain unopened.


## First pretrained seed update

B/pretrained seed 17 completed under the original one-thread process. Despite pretraining and the same fine-tuning pairs, it scored 0/60 numeric answers, 0/60 solver-valid numeric QEs, and 0/2 undefined cases correctly; all 62 generated answer routes failed syntax (44 `ParseError`, 18 `UnmatchedCharacter`). Premise, QE, and combined program exact-match rates were all 0.0. Independent ProbLog replay reproduced the outputs and all 60 gold numeric answers plus both gold inconsistent-evidence cases.

Component substitution again isolates both parser outputs as unusable on this development sample: predicted premises with gold QEs failed all 62 routes (44 `ParseError`, 18 `UnmatchedCharacter`); gold premises with predicted QEs failed all 62 (20 `ParseError`, 28 `UnknownClause`, 14 `UnmatchedCharacter`). This diagnostic does not identify why fine-tuning failed and does not establish a general representation or architecture limit.

B17 fit took 1,579.72 s (730 optimizer steps; mean train loss 1.06555); generation over all 187 inputs took 425.43 s and tokenization 0.094 s. The model had 439,440,896 parameter bytes. End-to-end development query execution was 425.59 s, of which ProbLog inference was 0.0617 s. These are one-thread descriptive measurements, not a performance comparison.

**The frozen development continuation gate is now `FAIL_ADEQUACY` for this candidate**: every B seed must have at least 95% solver-valid numeric QEs, and seed17 is 0/60. The preregistered gate therefore cannot pass and confirmation is prohibited. The remaining B seeds were completed only to preserve the planned seed-level variability record; all three B seeds fail the gate. H1 confirmation remains `NOT_RUN`; H2/H3 remain `NOT_TESTED`; no confirmation or official-test payload was accessed. The predictions, summary/state hash, independent replay, component audit, and updated manifest are archived in this directory.


A separate [posthoc predicate-symbol overlap diagnostic](../r80_output_vocabulary_diagnostic_20261206_r1/README.md) found all 759 HAILFINDER premise predicate occurrences unseen in the five-network fit targets. B17's generated premise identifiers have only 0.070 macro per-row symbol precision and 0.045 recall against gold, despite 0.481/0.441 QE symbol precision/recall; QE syntax and exact match remain 0/62. This is descriptive lexical overlap, not semantic accuracy or a cause determination, and did not alter the gate. The [analyzer](../../scripts/analyze_r80_output_vocabulary.py) and hashed JSON are archived separately.


## Second pretrained seed update

B/pretrained seed23 completed in the original one-thread process. It scored 0/60 numeric answers, 0/60 solver-valid numeric QEs and 0/2 undefined cases correctly; all 62 generated routes failed syntax (44 `ParseError`, 18 `UnmatchedCharacter`). Premise, QE and combined exact-match rates were 0.0. Independent ProbLog replay matched all 62 generated routes and reproduced every gold answer (zero oracle mismatches). The predicted-premise/gold-QE substitution also failed all 62 routes (44 `ParseError`, 18 `UnmatchedCharacter`); gold-premise/predicted-QE failed all 62 (19 `ParseError`, 27 `UnknownClause`, 16 `UnmatchedCharacter`). This remains a descriptive localization, not a cause finding.

Seed23 fit took 1550.33 s (730 optimizer steps; mean training loss 1.06645); generation over 187 inputs took 436.92 s and tokenization 0.091 s. Model state hash: `2c7a115856f1b499f77a6dae0935bff86ca5c1ec8c89a762ad5118be34b14197`. End-to-end development query time was 437.10 s, including 0.0864 s ProbLog inference. These are single-thread descriptive timings. Predictions, fit summary, independent verification, component audit and hashes are stored alongside seed17.

The registered gate is already `FAIL_ADEQUACY` due to B17. B/pretrained seed41 is now complete and also cannot pass the gate. H1 confirmation remains `NOT_RUN`; H2/H3 remain `NOT_TESTED`; no confirmation or official-test data were accessed.


## Third pretrained seed and full development screen

B/pretrained seed41 completed in the original one-thread process at 16:35:33 UTC. It scored 0/60 numeric answers, 0/60 solver-valid numeric QEs, and 0/2 undefined cases correctly; all 62 generated routes failed syntax (20 `ParseError`, 42 `UnmatchedCharacter`). Premise, QE, and combined exact-match rates were 0.0. Independent ProbLog replay reproduced every predicted route and all gold outputs. Predicted premises with gold QEs failed all 62 routes (20 `ParseError`, 42 `UnmatchedCharacter`); gold premises with predicted QEs also failed all 62 (26 `ParseError`, 25 `UnknownClause`, 11 `UnmatchedCharacter`). This diagnoses invalid outputs in both parser components but does not identify the training cause.

Seed41 fit took 1,550.44 s (730 optimizer steps; mean training loss 1.06496); generation over 187 inputs took 429.46 s and tokenization 0.099 s. Model state hash: `2e673a6002bdf4d9f987751992778faff8189bcafe6496406855c61ee67a5132`. End-to-end development query time was 429.67 s, including 0.1084 s ProbLog inference. These single-thread component timings are descriptive and are not a benchmark against another architecture.

The complete six-seed development screen is now saved in `summary.json`, `predictions_all_six.jsonl`, and `verification_full_six_seeds.json`. Independent replay passes for 372 QEs across 1,122 prediction rows, with exact gold-oracle agreement. All six seeds have 0/60 numeric accuracy and 0/60 solver-valid QEs; every one of the 372 routes fails syntax (190 `ParseError`, 182 `UnmatchedCharacter`), and all premise/QE/all-program exact-match rates are zero. The independently recomputed seed means are A=0%, B=0%, B−A=0 pp; all B seeds fail the registered ≥95% solver-validity threshold, so `continue_to_confirmation=false`. The 10,000-draw development bootstrap is [0,0] pp, but it resamples only the single HAILFINDER source network and is a low-resolution diagnostic, not a confirmation interval.

The first full verifier attempt replayed the predictions but exited at its final gate comparison because it expected flat `A_mean_numeric_accuracy`/`B_mean_numeric_accuracy` keys while the frozen runner stores nested method summaries. The failure is preserved in `verification_full_attempt_001_schema_failure.log`. A separate verifier, `experiments/r80_quite_h1/verify_h1_gate_schema_v2.py`, independently replays all rows and normalizes the two equivalent gate schemas without changing any metric or threshold; it passes. Its hash and full output are recorded in `attempt_manifest.json`. The development gate is `FAIL_ADEQUACY`; H1 confirmation remains `NOT_RUN`, H2/H3 remain `NOT_TESTED`, and no confirmation or official-test data were accessed.
