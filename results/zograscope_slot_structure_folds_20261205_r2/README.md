# R27 slot-annotated structure folds r2

Status: **FROZEN TRAIN-ONLY FOLDS; INDEPENDENT AUDIT PASS**. Only pinned official train CSV was used. The raw-NL and bracketed-slot tasks remain separate; no official validation/test/length split or graph dump was accessed.

| Seed | Train rows | Validation rows | Eligible/scored labels | Eligible-class train rows | Single-query-label train-only rows |
|---:|---:|---:|---:|---:|---:|
| 17 | 1,946 | 959 | 400 / 400 | 1,844 | 102 |
| 23 | 1,950 | 955 | 400 / 400 | 1,848 | 102 |
| 29 | 1,941 | 964 | 400 / 400 | 1,839 | 102 |

The independent audit reports zero raw-query group overlap, zero exact `nl_bracketed` input overlap, zero unsupported or ineligible validation labels, and complete row coverage for all seeds. The r1 count-label ambiguity is preserved in the adjacent history directory and does not affect these memberships.

Source SHA-256: `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`; Git blob `f126b8ad663ca81c37547650efad99247a4288ce`. Fold JSON SHA-256 is in `SHA256SUMS`. Reproduce with `scripts/build_r27_slot_folds.py`; verify independently with `scripts/verify_r27_slot_folds.py`. No raw text, target query or graph data is archived.

This is fold preparation only, not parser performance, H1/H2/H3 or a blind evaluation. Next run the preregistered slot-conditioned structure comparison under [`R27_SLOT_ANNOTATED_STRUCTURE_PLAN.md`](../../research/R27_SLOT_ANNOTATED_STRUCTURE_PLAN.md).
