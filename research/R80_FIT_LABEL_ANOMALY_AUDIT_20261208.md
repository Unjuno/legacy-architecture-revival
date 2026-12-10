# R80 fit source/target discrepancy (2026-12-08)

Status: **FIT_SOURCE_PAIR_DISCREPANCY** for one row; broader label quality remains unassessed.

## Evidence

R80 fit row `ALARM / alarm0 / premise index 17` says: “If Intubation is done correctly, but the tube is kinked and the ventilator tube is in state LOW, the pressure in the system will be HIGH in 45 out of 100 cases, LOW or NORMAL in 25 cases, and ZERO in 5 cases.” Its target is:

```prolog
0.5::pressure(zero); 0.25::pressure(low); 0.25::pressure(normal); 0.45::pressure(high) :- intubation(normal), kinkedtube, ventilatortube(low).
```

The probabilities in the target sum to 1.45. More directly, “ZERO in 5 cases” corresponds to 0.05 in a 100-case frequency, while the target gives 0.5, a tenfold difference. The wording “LOW or NORMAL in 25 cases” does not establish whether that count applies to each state or jointly, so no claim about those two components is made.

This pair is present in the official repository at pinned commit `2d5197b867452da937ab9cd44091ec962da8a0b4`, not introduced by the R80 builder: `alarm0.json` SHA-256 `4c6948b938328f85c91b965b4b30e2599f3be3fdb7e054364ff69787cb3c0211` and `problog_data/premises/alarm0.pl` SHA-256 `3a38fb1f0115e7af577922b5e088796c2c6c180ea989236d20c853263a4bc4f4` match the corresponding source hashes in the archived data manifest. The exact upstream file pair was checked by the audit script.

## H/T/D/C/U

* **H:** Is the selected fit text/ProbLog target pair internally consistent for this sentence?
* **T:** Locate the fixed fit row, compare its exact text and target to both pinned official source files, verify file hashes, and compare the explicit 5/100 frequency with the target probability.
* **D:** Exact source pair confirmed; target sum is 1.45 and `pressure(zero)` is 0.5 versus 0.05 from the sentence. Classify this row as a high-confidence text/target mismatch, with a separate wording ambiguity for “LOW or NORMAL.”
* **C:** The “LOW or NORMAL” phrase may mean 25 each or 25 combined; that does not reconcile `ZERO in 5 cases` with `pressure(zero)=0.5`. A source data-generation error or incorrect target value are possible; their history is not known.
* **U:** This is a targeted, single-row audit, not a review of all source/target semantics. No independent human adjudication has occurred. It does not prove this defect caused R80 training failure or invalidate all official examples.

## Licensed source-candidate corroboration (fit-only, exploratory)

A later comparison against BNMA Alarm record 79 (asset explicitly labeled CC-BY-SA, DNE SHA-256 `20fee777c7679b74ee77e37bafd677d2da621b0bae476296e4e5b15f338b6f94`) found the candidate `PRESS` CPD for `INTUBATION=NORMAL, KINKEDTUBE=TRUE, VENTTUBE=LOW` assigns `PRESS=ZERO` probability 0.05. That agrees with the sentence's 5/100 but not the fit target's 0.5. The candidate matches all seven `alarm0` parent structures and 146/150 CPT cells, so this independently strengthens the interpretation that the target value 0.5 is a likely transcription/serialization error. However, QUITE does not explicitly map `alarm0` to BNMA record 79 and four CPT values differ; therefore treat the origin attribution as likely, not proven. The same candidate has a different but internally normalized MINVOLSET prior (0.05/0.9/0.05) than QUITE's text/target (0.025/0.95/0.025), so do not generalize the PRESS finding to that node. See [BNMA structural comparison](../results/r80_alarm0_bnma_candidate_20261208_attempt001/README.md) and [posterior replay](../results/r80_alarm0_bnma_candidate_20261208_attempt002/README.md).

## Research consequence

R80's original all-zero route result remains unchanged: the observed outputs failed syntax, and the report did not establish a training cause. The discrepancy suggests that source/target quality can confound future language-to-program studies. Before any new development scoring on this family, preregister a fit-only integrity audit policy and a deterministic handling rule for flagged pairs; do not silently correct this example or use it to tune a model. Keep it in the original fit archive and report any exclusion/correction as a separate, pre-scoring amendment. The fresh R80 split remains unregistered, and no held-out payload was accessed. See [audit archive](../results/r80_fit_label_anomaly_20261208_attempt001/README.md) and [AST inventory](R80_FIT_TARGET_AST_AUDIT_20261208.md). Overall objective remains **ACTIVE / NOT COMPLETE**.


QE2 follow-up (2026-12-08): a separate float64 factor-variable-elimination implementation over the hash-verified BNMA candidate reproduces posterior 0.24668883199999997, agreeing with both the earlier full enumeration and the archived fit ProbLog execution. The official stored answer remains 0.2486338. The query/evidence source row and ProbLog target align, and changing the MINVOLSET prior does not affect this posterior; the discrepancy source is still unknown. This corroborates a computational-route consistency finding only; it does not validate candidate source identity or identify a mislabeled gold. See [QE2 replay archive](../results/r80_alarm0_qe2_variable_elimination_20261208_attempt001/README.md).

### Addendum: scope of source-version uncertainty (2026-12-08)

The original D-labeled “high-confidence text/target mismatch” remains directly supported by the paired QUITE fit premise and target: the sentence states a count of 5/100 while the target assigns 0.5, yielding an AD mass of 1.45. However, the later “likely transcription/serialization error” attribution relied partly on the BNMA candidate. Historical sources now establish multiple same-structure ALARM parameterizations, and the exact QUITE source version is unknown. Therefore the fit pair demonstrates an internal text/target inconsistency, but neither the BNMA comparison nor this audit identifies its cause. Keep the source mismatch as an annotation-integrity finding; do not present it as a proven network-source error or a cause of model failure. See [variant screen](../results/r80_alarm_parameterization_variant_screen_20261208_attempt001/README.md).
