# R80 official fit-answer audit — attempt 002

Date: 2026-12-08. Status: **FAIL_FIT_GOLD_ANSWERS; EXPLORATORY SOURCE INTEGRITY AUDIT**.

This is a source-bound rerun of attempt001 with explicit checks that the selected fit training JSONL, the attempt003 IR file, and the IR run manifest agree on SHA-256, row counts, row identities, and original target hashes. Official fit JSONs are fetched from pinned QUITE commit `2d5197b867452da937ab9cd44091ec962da8a0b4` and checked against the existing source archive hashes before labels are read.

## Results

- 153 fit QEs compared to official source JSON answers using the R80 execution adapter and exploratory absolute numeric tolerance 1e-6.
- 133/153 match: 127 numeric and 6 inconsistent-evidence sentinels.
- 20/153 differ: 16 official numeric answers return inconsistent evidence under CHILD/child2 targets; four numeric discrepancies occur at ALARM/alarm0 QE 2 and INSURANCE/insurance1 QE 2, INSURANCE/insurance2 QEs 15 and 22.
- CHILD/child2 has 44 premise target rows, all using entity constant `child`; all 17 QE targets use `person`. A post-hoc counterfactual substitution from `(person,` to `(child,` in the QE targets matches all 17 official labels within 1e-6 (16 numeric, one inconsistent sentinel). This strongly suggests an entity-alignment mismatch in this subnetwork's training pairs, but because the replacement was selected after seeing the failures, it is exploratory and does not prove how labels were generated.
- The four other numerical discrepancies remain unexplained. The 1e-6 threshold was not preregistered and is not a confirmatory gate.

## Interpretation

Attempt003's `PASS_AST_AND_ADAPTED_POSTERIOR_PARITY` means its original and compiled execution paths agree; it does not mean every source answer is reproduced. This audit finds shared answer mismatches, especially the CHILD entity mismatch. Do not use the 16 CHILD rows as clean supervised semantic training examples without resolving source integrity. The known ALARM natural-language/target discrepancy exists but has not been shown to explain its QE 2 difference.

Fit-only source-integrity evidence; no model, held-out data, H1/H2/H3, efficiency, or historical failure cause was tested. Next: audit the pinned source-generation conventions and how entity placeholders should be resolved; diagnose the four numeric differences; preregister label tolerance and integrity rules before any new data/model run.

## Reproduction

```sh
PYTHONPATH=/tmp/lav-problog-2.3.0 python experiments/r80_typed_records/audit_fit_json_answers.py --run-dir results/r80_fit_ast_ir_roundtrip_20261208_attempt003 --output results/r80_fit_gold_answer_audit_20261208_attempt002/verification.json
PYTHONPATH=/tmp/lav-problog-2.3.0 python experiments/r80_typed_records/probe_child2_entity_alignment.py --output results/r80_fit_gold_answer_audit_20261208_attempt002/probes/child2_entity_alignment.json
```

Attempt001 is preserved, along with the exact runner snapshots used there.

A separate one-row post-hoc intervention changed the known ALARM premise 17 `pressure(zero)` weight from 0.5 to 0.05 and left the ALARM/alarm0 QE 2 posterior unchanged at 0.246688832 (official answer 0.2486338). This particular known text/target discrepancy therefore does not explain that query's difference in this route. See `probes/alarm_known_anomaly_effect.json`; it is a single exploratory check, not a broad causal analysis.
