# Execution-cost evidence ledger — attempt 001

Date: 2026-12-10. Status: **PASS_DOCUMENT_AUDIT; NO_NEW_MEASUREMENTS**.

This immutable attempt stores the retrospective comparison of archived HDC and FAUSTUS-style runtime evidence. It does not pool raw timings or claim a new benchmark. Each number is linked to its source report and remains subject to that study's own host, backend, quality gate, and input boundary.

## Reproduction / verification

From repository root:

```sh
sha256sum -c results/execution_cost_evidence_ledger_20261210_attempt001/SHA256SUMS
```

The command verifies the ledger and this archive note. Source reports are linked in the ledger and remain individually preserved in their original result directories.

## Audit result

The document audit checked the reported R0 latency/state figures, R24 ratio, R68 speed failure, R69 Q≥128 condition, R70 interval range, R75 independent-review gate, ACTIVE status, and existence of every cited source report. All checks passed. This is not independent replay of the experiments.

## Scope

The evidence supports conditional classical execution advantages on supplied structured one-step inputs at high query density (R69/R70), and a narrow R61 typed-path result. It does not provide an end-to-end language-to-answer result satisfying the program's quality and ≥2× cost targets. R0 HDC latency values are archived measurements; R24 source replay did not freshly time; R25's archived speed does not override its quality failure. Overall goal remains **ACTIVE / NOT COMPLETE**.
