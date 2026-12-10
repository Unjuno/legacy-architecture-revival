# bAbI Task 15 train-only source alignment

**Frozen script output: `FAIL_SOURCE_ALIGNMENT`; written-decision conformance: `UNCERTAIN_IMPLEMENTATION_DEVIATION`.** This is a train-only candidate/source audit, not an architecture experiment. The audit script was committed before the English 1k training member was opened. The written D criterion omitted morphology and a standalone bijection condition enforced by code. More importantly, the pinned generator README explicitly identifies that codebase as a rewrite that cannot reproduce the original public dataset exactly; exact structure comparison against it cannot adjudicate archive validity. The frozen script output remains unchanged and is interpretable only as a mismatch against that rewrite. See [`DECISION_CONFORMANCE_ADDENDUM.md`](DECISION_CONFORMANCE_ADDENDUM.md), [`SOURCE_RELATIONSHIP_ADDENDUM.md`](SOURCE_RELATIONSHIP_ADDENDUM.md), and the [lineage audit](../babi_task15_generator_lineage_audit_20261208_r1/REPORT.md). The official test, 10k variants, Hindi and shuffled variants remain unopened. No model or checkpoint was loaded.

## Registered audit outcome

The permitted member contains 3,000 rows: 250 stories, each with eight facts and four queries (1,000 total). The fixed parser recognized 1,000 actor-category facts and 1,000 category-fear facts. All 1,000 queries referenced the corresponding two fact lines, but the preregistered exact generator-alignment gate failed:

- 237/250 stories did not have the four distinct actor-to-category assignments required by pinned `Deduction.lua`.
- 224/250 stories did not query four distinct actors (305 repeated actor-query occurrences).
- The frozen parser expected plural answer labels; only 242/1,000 labels matched that exact representation.
- The immutable preflight record has 1,761 error checks and `FAIL_SOURCE_ALIGNMENT`.

The archive and member hashes, exact per-category errors, parser SHA and scope flags are in [`audit.json`](audit.json). This file is the unchanged output of the registered parser; no errors or decision were removed.

## Exploratory post-hoc diagnosis

A separate post-hoc train-only diagnostic, clearly outside the registered gate, found that the released answer labels are singular (`cat`, `mouse`, `sheep`, `wolf`). After singular/plural normalization, all 1,000 answers agree with the actor→category→fear path and all 1,000 stored support pairs identify that path. However, only 13/250 stories have the one-to-one four-category mapping required by the inspected generator source. See [`POSTHOC_DIAGNOSTIC.md`](POSTHOC_DIAGNOSTIC.md), [`posthoc_diagnostic.json`](posthoc_diagnostic.json), and the separate diagnostic script.

This means the frozen script's FAIL is **not evidence that the released task is invalid or that its two-edge answer semantics are wrong**. The repository itself warns that its rewrite cannot reproduce the original dataset exactly; exact lineage remains unresolved. The conformance status is uncertain, and the output remains a valid record of what the frozen implementation reported—not an unambiguous preregistered dataset/source failure. The post-hoc normalization cannot retroactively change that output or establish which original generator revision produced the data. The addenda do not overwrite `audit.json` or alter the test boundary.

## Limits and decision

This is still not H1, H2, or H3. It does not compare learned representations, marker passing, a neural baseline, or full-path costs; it does not establish data identity for the test split, natural-text competence, or historical failure cause. The 250-world training member is now development data. Keep the public test unopened. Task 15 remains a narrow fallback below R75; proceed only with a separate protocol that handles the observed singular labels, does not assume the pinned generator's bijection, verifies source/test provenance, and has a non-ceiling compositional design. A result on this toy task cannot establish the project-level efficiency target.

## Reproduction

Registered run on Python 3.12.14 / Linux x86_64, after commit `403b27f`:

```bash
python scripts/audit_babi_task15_train.py --report results/babi_task15_train_preflight_20261208_attempt001/audit.json
```

The expected exit code for the archived frozen result is 2 (`FAIL_SOURCE_ALIGNMENT`). The post-hoc analysis is reproducible with:

```bash
python scripts/diagnose_babi_task15_train_posthoc.py --report results/babi_task15_train_preflight_20261208_attempt001/posthoc_diagnostic.json
```

The second command is exploratory and does not revise the registered gate. No raw story, question, answer row, entity name, or support line is included in the archive.
