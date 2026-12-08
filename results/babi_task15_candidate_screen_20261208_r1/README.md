# bAbI Task 15 candidate screen

**Decision: KEEP AS A NARROW FALLBACK; DO NOT DISPLACE R75.** This source-only screen found a tightly controlled two-edge property-inheritance task. It did not read any Task 15 examples or measure a model/architecture.

## Hypothesis and screen

- **H:** Task 15 could test an individual→category→category-property inference chain with a fixed graph propagation mechanism.
- **T:** Inspect the 2015 primary paper's task definition and reported baselines, the pinned `Deduction.lua` generator source, and license/provenance metadata only.
- **D:** Advance only if a fresh independently auditable compositional split can avoid ceiling and directly test the same full-path mechanism. The source generator uses four actors/four animal classes, eight facts, and four two-support queries per world. The paper reports 100% for two MemNN variants, 96% for the structured-SVM external-resource baseline, and 100 examples for the combined MemNN to reach 95%. Thus the released standard task is not selected as the primary H1/H3 candidate.
- **C:** The archived data may not match this pinned generator exactly; the paper's scores are not reproduced; simple task difficulty does not establish the limits of marker passing.
- **U:** No examples, labels, checkpoints, split rows, model, H1/H2/H3, runtime, or memory measurements were accessed or run.

Complete analysis, reproduction details, and references: [candidate screen](../../research/BABI_TASK15_CANDIDATE_SCREEN_20261208.md).

## Source fingerprint

The pinned generator path is `lua/babi/tasks/Deduction.lua` at commit `ccd8fd6af76d35346109e7bb5f7de9138d055e01`; Git blob `91d5254a87f867d109a88c90fefbd78f65d09d4d`, 2,351 bytes, SHA-256 `c60e7b47c5005a39fc3611f9247993573bd50deb11de8f28b5eed3235b2e9b9a`. Its top-level `LICENSE.md` is BSD-style software licensing; bAbI data are separately listed as CC BY 3.0 in the local archive README. Source copies were not added to this repository.

The primary paper facts are keyed to arXiv:1502.05698 v10, printed §3/Table 2 (pp. 4–5), Table 3 (p. 7), and §6 (p. 9). Its results are cited as historical reports, not local measurements. The exact source file SHA, URL, and commit are recorded above; no dataset byte fingerprint is claimed.

No experiment is registered or run. The next gate is a source/data identity audit and data-free design for a new held-out composition split, before any Task 15 training examples are opened. R75 remains primary pending independent review; the overall objective remains ACTIVE / NOT COMPLETE.
