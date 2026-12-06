# R80 attempt 001: partial seed result

**Status: PARTIAL_ATTEMPT; overall H1 NOT_RUN.** This archive contains one of six planned model/seed runs: random-initialized T5-small, seed 17. The complete run did not finish, so this is not the preregistered H1 result and does not authorize confirmation data access.

## Observed seed

- Fit: 583 examples, 5 epochs, 730 optimizer steps, 1,571.95 seconds training time, CPU one thread.
- Model state: 439,440,896 parameter bytes; SHA-256 in `attempt_manifest.json`. The checkpoint itself is not archived.
- HAILFINDER development: numeric posterior accuracy 0/60; solver-valid 0/60; undefined-posterior correctness 0/2.
- All 62 QE executions failed with `UnmatchedCharacter` in the generated ProbLog, while gold programs reproduced all 60 numeric answers and both inconsistent-evidence cases.
- The committed partial-capable verifier independently replayed all 62 QE programs through ProbLog, matched those counts exactly, and reproduced all gold answers with zero oracle mismatches; its output and SHA are archived.

The saved predictions have 0.0 premise-program, QE-program, and combined exact-match rates. Measured component sums were 231.713 s premise tokenization/generation, 112.261 s QE tokenization/generation, 0.0648 s ProbLog inference, and 344.039 s end-to-end across 62 QEs (including the shared premise parse once). These are CPU one-thread component sums, not a cross-architecture speed benchmark. This seed failure diagnoses that random initialization under this fixed training recipe did not learn a usable parser in the observed run. It cannot establish the three-seed development gate, a general historical failure cause, or a classical mechanism limit. H1/H2/H3 remain unproven. No confirmation or official-test payload was requested.

A posthoc component audit isolates the syntax breakdown: predicted premises combined with gold QE blocks fail on all 62 QEs with `UnmatchedCharacter`; gold premises combined with predicted QE blocks also fail on all 62 (48 `UnmatchedCharacter`, 9 `ParseError`, 5 `UnknownClause`). Both parser components independently make the observed route unusable. This diagnostic does not identify why training failed and was not used to tune the run. See `failure_component_audit.json`.

## Reproduction and limitations

The exact runner, source data hashes, model revision/artifact hash, environment versions, output hashes, fit time and remaining planned runs are in `attempt_manifest.json`. The initial verifier report is `verification_A_random_t5_17.json`; after the seed-aware bootstrap amendment, the partial replay was repeated as `verification_A_random_t5_17_v2.json`. Version 3 additionally computes syntax exact-match rates and solver status counts. The partial route correctly emits no bootstrap or gate. The per-example generated and gold programs are in `predictions_A_random_t5_17.jsonl`; the seed metrics and model-state hash are in `intermediate_A_random_t5_17.json`.

The neural checkpoints were not saved, so reproducing generation requires retraining from the pinned revision, frozen data and committed code. The verifier independently replays answer paths from saved generations, not neural generation. The original process is now on A/random seed 41; its two completed seeds are kept in separate files within this archive, with all result and verification hashes listed in `attempt_manifest.json`. If seed41 finishes, append its distinct files and update the manifest without replacing previous seed outputs.

## Second seed update

A/random seed 23 has also completed in the original one-thread process. It independently scored 0/60 numeric answers and 0/60 solver-valid numeric QEs; all 62 predicted programs failed syntax (44 `ParseError`, 18 `UnmatchedCharacter`). Premise exact match, QE exact match, and combined exact match were all 0.0. The independent verifier reproduced these values and all 60 gold numeric answers plus both gold inconsistent-evidence cases. The per-example predictions, fit summary/model-state hash, and verification output are saved alongside seed 17. The original process then continued with seed 41; these first two seeds remain a partial A-only result, not the H1 gate.

Seed 23 component substitution gives the same diagnosis: predicted premises plus gold QE fail all 62 routes (44 `ParseError`, 18 `UnmatchedCharacter`), while gold premises plus predicted QE fail all 62 (54 `UnmatchedCharacter`, 6 `UnknownClause`, 2 `ParseError`). The full generated route yields 44 `ParseError` and 18 `UnmatchedCharacter`. See `failure_component_audit_A_random_t5_23.json`.
