# R57 HDC reproducibility audit

**Status: existing HDC records are audited; several key runs reproduced exactly. No HDC result establishes an overall efficiency win.** This retrospective audit used each study's frozen verifier or archived hash manifest. It adds no new data split and did not tune on prior test/validation records.

## Replayed now

| Study | Audit result | Scientific interpretation retained |
|---|---|---|
| R0 digits pilot | Historical pilot verifier PASS: 21 method/seed rows, 9,450 clean predictions. Exact run_02 reproduction verifier PASS: all clean predictions, labels, indices, and aggregates match. | Fixed-split reproduction only. Distilled MLP: 97.78% / 23,848 bytes / 7.80 µs batch-1; HDC variants do not beat the compact MLP in this task. No broad claim. |
| R22 FewRel lexical HDC | Independent train replay PASS, 30 episodes / 885 source instances, 40.53%. | Fixed lexical candidate misses its 50% continuation gate. |
| R23 FewRel position/role HDC | Independent train replay PASS, 120 episodes / 6,000 queries. A 63.18%, B 29.98%; B−A −33.20 pp, 95% CI [−35.73, −30.50]. | H1 FAIL for this registered representation. |
| R24 FewRel MiniLM→HDC | Independent replay PASS, 120 episodes / 7,915 inputs. A 62.02%, B 74.40%, C logistic on same HDC features 75.98%. H1 +12.38 pp, 95% CI [+9.47,+15.25]. H3 C/B time ratio 1.051×, CI [1.046,1.055]. | H1 passes the train-only screen; H3 speed gate fails. Full MiniLM+projection path 200.50 s versus lexical A 6.21 s, so the representation gain costs much more end-to-end time. |
| R25 sparse student distillation | Independent online-path replay PASS with one preserved batch-context discrepancy: 214/5,590 teacher labels change between mixed batches and the actual deployment batch path. Deployment teacher 49.91%, distilled student 36.71%; Δ −13.20 pp, CI [−14.28,−12.13]. Student is 26.26× faster, 7.86 MB versus teacher 23.62 MB. | H2 FAIL for this student because of accuracy. Peak-RSS result remains invalid and is not used. |

R24 and R25 replays used the hash-locked CPU ONNX/tokenizer environment and pinned MiniLM revision. R25's verifier recorded 162.8 seconds. We did not capture a dedicated wall-time measurement for the R24 verifier. Reports and exact commands are in `replays/` and `checks/`.

## Archived integrity checks, not rerun evaluations

- R30 public FewRel validation's full `SHA256SUMS` passed for runner, verifier, data manifest, prediction archive, independent audit and descriptive analysis. Its already archived independent audit reports 6,000 predictions replayed, H1 PASS on that public validation and H3 FAIL at 1.062× speed ratio. The validation prediction replay was not repeated here.
- R32's invalid first dev attempt checksum manifest passed; the saved independent audit files for corrected train/test R2 are retained unchanged. Its public test was not reopened: the archived report gives 3.261% MiniLM-HDC micro-F1 versus 0.982% lexical HDC, +2.279 pp (CI [+2.033,+2.546]), while absolute performance is weak. H2/H3 remain unrun.
- Existing R22–R25 and R32 result files without a prior sum manifest now have SHA-256 entries in `profile.json`; these hashes fingerprint current archived files but do not substitute for the independent replays above.

## What the audit supports

The files reproducibly show that better representations can improve a fixed HDC mechanism on some FewRel/FIRE screens (R24/R30/R32), while other feature constructions fail (R23). That separates representation effects from execution-mechanism performance. The tested HDC path has **not** demonstrated the project's practical lightweight objective: R24's attention-backed feature path is much slower; R25's attention-free student is fast but loses 13.2 percentage points; R0's compact MLP is faster/smaller; and R30's same-feature logistic baseline is not 2× slower than HDC. No HDC result establishes historical failure causes.

The next priority is FAUSTUS-style semantic inference with explicit multi-step proof targets and no inference-time teacher. CodRED is parked because its released evidence-path supervision does not match the full source-article retrieval setting. The fresh candidate search will prioritize interpretable proof traces, source provenance, and CPU-bounded execution.

## Reproduction

R0 commands are in `checks/`; R22–R25 use the committed verifier scripts and `train_wiki.json` at the author-pinned FewRel revision. R30/R32 are deliberately archive-only integrity checks here. This report is not a new H1/H2/H3 evaluation.
