# R57 retrospective HDC reproducibility audit

Date: 2026-12-05. This is an audit of existing HDC experiments, not a new preregistered model evaluation. The goal was to reproduce runs where the data boundary allowed it, verify checksummed historical outputs, preserve invalid/negative results, and decide whether to keep prioritizing HDC or move to a fresh FAUSTUS-style semantic-inference candidate.

## Audit policy

- Re-run committed verifiers for bundled digits and already-open FewRel **train-only** sources (R22–R25). R24/R25 used the pinned public MiniLM ONNX model, lock-hashed dependencies, and `/tmp/fewrel_train_wiki.json` whose SHA-256 matches the archived author-pinned source. No source text was copied into this repository.
- For already opened one-time public evaluation members (R30 FewRel validation and R32 FIRE test), do not rerun prediction or tune. Verify the archived `SHA256SUMS` where present and read the existing independent audit only.
- Treat a verifier exit code of zero / exact report match as reproducibility of that run only. Do not promote retrospective replay to a new split or independent scientific replication.

## Results

| Record | Current audit | Result and boundary |
|---|---|---|
| R0 HDC digits pilot and run_02 reproduction | Both verifier scripts pass; exact 21 method/seed rows and 9,450 clean predictions match. | Fixed split reproduced. Distilled MLP remains more accurate, smaller and faster than HDC variants here. Perturbed-test predictions were not archived, and no energy/peak RSS was measured for the pilot. |
| R22 FewRel lexical HDC | Independent train replay PASS (30 episodes, 885 source instances). | 40.53% and below the 50% continuation threshold; candidate parked. |
| R23 positional/role-bound HDC | Independent train replay PASS (120 episodes, 6,000 queries). | H1 FAIL for this registered encoding: 29.98% versus 63.18%; Δ −33.20 pp, hierarchical 95% CI [−35.73,−30.50]. |
| R24 MiniLM→HDC | Independent train replay PASS; all 120 episodes and A/B/C predictions reproduce. | H1 training-screen PASS, +12.38 pp [9.47,15.25]. H3 FAIL_NARROW: logistic on the same vectors is slightly more accurate and is only 1.051× slower; complete MiniLM path is about 32× the lexical path in the original run. |
| R25 sparse distillation | Online deployment-path independent replay PASS, with the preserved 214/5,590 teacher batch-context divergence. | H2 FAIL for this setup: student −13.20 pp [−14.28,−12.13] despite 26.26× speed and smaller serialized model. Inherited `ru_maxrss` is invalid and excluded. |
| R30 FewRel validation | Existing checksum manifest passes all seven artifacts; previously archived independent audit says `PASS_R30_INDEPENDENT_REPLAY`. Predictions were not rerun. | H1 public-validation PASS, H3 narrow FAIL at 1.062×. Public validation is not a hidden blind set; this audit did not reopen it. |
| R32 FIRE R1 and R2 | R1 invalid-run checksum manifest passes. Existing R2 train and one-time test independent audits are retained unchanged; the public test was not reopened. | R2 reports H1 relative improvement on test (+2.279 pp; CI [2.033,2.546]) but only 3.261% micro-F1; no H2/H3. This is not adequate task performance or a practical efficiency result. |

## Interpretation and next research priority

The audit confirms candidate-specific H1 representation benefits (R24, R30, R32) while a positional HDC encoding fails (R23). It also confirms that the project has not demonstrated a lightweight end-to-end advantage: R0 favors the MLP, R24's encoder path is costly and H3 misses the 2× target, R25 is faster but loses too much accuracy, and R32 requires MiniLM at inference with low absolute F1. H1, H2 and H3 remain distinct; none of these results establishes a historical cause.

Per the project's priority, the next cycle shifts to **FAUSTUS-style semantic inference** and proof-bearing multi-step tasks. Synthetic graph-search equivalence (R21b) is not enough, and CodRED is parked because released evidence-path supervision does not reproduce its full Wikipedia retrieval setting. Search for an openly licensed, compute-bounded dataset with explicit reasoning traces and source-grouped evaluation before choosing the next implementation. Keep HDC as a reusable representation baseline rather than the active architecture hypothesis.

Machine used for replay: Linux x86_64; Python 3.12.14; five visible AMD EPYC 9V74 CPU cores; no NVIDIA GPU; ~17 GiB RAM. R24/R25 dependency versions and model revision are in the archived run manifests and R57 profile. Full replay reports, command logs, result-bundle hashes and verifier statuses: [`R57 archive`](../results/hdc_reproducibility_audit_20261205_r1/README.md).
