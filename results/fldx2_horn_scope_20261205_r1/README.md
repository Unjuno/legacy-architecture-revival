# R60 FLDx2 safe-Horn scope feasibility

**Decision: `SCOPE_FAIL`; independent audit: `INDEPENDENT_AUDIT_PASS`.** On the frozen 99,998-row analysis population, 613 records met the registered bounded fragment, below the 10,000-row gate. Per-`proof_label` counts were `PROVED=222`, `DISPROVED=215`, `UNKNOWN=176`, each below the 1,000-row floor. No validation/test data were read and no model was trained.

## H/T/D/C/U

- **H:** The bounded safe universal-Horn fragment has enough balanced train support to justify a later proof-engine comparison.
- **T:** Stream the SHA-pinned FLDx2 train shard only; exclude the two preview pairs; parse formulas independently in the profiler and Pratt-parser verifier; apply fixed bounds of at most 8 premise blocks, 16 distinct atom patterns, and 20 AST nodes. Save aggregates and hashes only.
- **D:** **FAIL.** 613 records qualify; all three `proof_label` classes are under their 1,000-record minima. The independent verifier matches all recomputed counts, distributions, parser failures and the canonical-tree fingerprint-set digest exactly (no mismatches).
- **C:** Corpus synthesis and scope exclusions may make this fragment unusually scarce; the scope definition could omit useful deduction examples. This is a feasibility screen, not evidence about executor accuracy or comparative speed.
- **U:** No H1/H2/H3 finding, no proof-search result, no claim about natural-language understanding or historical failure causes. The `PREFLIGHT_FAIL` from R59 remains unchanged.

## Recorded aggregates

- Dataset revision `4ed4bc0dac57ebe4b34020070f29f8105d672e57`; train shard 146,752,870 bytes; SHA-256 `fd6c71ab50e05c0cc633cb8d7df3b03b9697d3e5afd0651b5460332e7fd2d429`.
- 100,000 rows scanned; 2 preview-pair matches excluded; 99,998 rows analyzed.
- 613 in-scope rows: `PROVED=222`, `DISPROVED=215`, `UNKNOWN=176`. Candidate cross-tab agreed between proof/world labels for all rows.
- 495 formula parse failures were counted and excluded from the fragment.
- Candidate proof-list support: 479 rows with one positive proof entry; 134 with zero. Fingerprint excess duplicates: 250.
- Per-block candidate counts: 1:304, 2:136, 3:57, 4:35, 5:32, 6:11, 7:17, 8:21.
- Profiler: Python 3.12.14, pyarrow 18.1.0, Linux x86_64, five-CPU environment inherited from R59.

## Attempts and reproducibility

`attempt_001/profile.json` is the original aggregate profile. `verification_initial_failure.json` preserves the first verifier error. After fixing an out-of-range access in variable extraction, the independent verifier completed with `INDEPENDENT_AUDIT_PASS` and zero mismatches. The corrected verifier code and exact rerun command are in [R60 instructions](../../experiments/r60_fldx2/README.md). `SHA256SUMS` pins all archived outputs. The raw public train shard is not copied into the repository.

## Interpretation and next action

R60 does not justify spending held-out data on this precise safe-Horn comparison. Do not widen this scope post hoc to chase the count threshold. Preserve this negative feasibility result and select a separate candidate with a train-only, source-grounded feasibility protocol, or return to the project's already registered semantic inference line. Validation and test remain unopened for R60.
