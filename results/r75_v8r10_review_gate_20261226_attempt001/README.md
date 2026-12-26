# R75 v8 r10 pre-data review gate — attempt001

**Status: `FAIL_DO_NOT_GENERATE; R10 PREPARED FOR INDEPENDENT REVIEW`.** The only r9→r10 template-record change is L020-D `surface_argument_order` from `['b','a']` to `['a','b']`. The candidate wording, task, labels, and splits remain unchanged. This removes the single surface-order validator error; it does not complete any human review.

## H / T / D / C / U

- **H:** Updating the L020-D argument-order metadata to match its unchanged visible placeholder order removes exactly that mechanical error and changes no other template-record field.
- **T:** At clean source commit `c6f91cc2470a28da48f5411606fe07d65677ec83`, compare full r9/r10 registries after normalizing only top-level lineage metadata and L020-D order, then run the registry validator, metadata completeness diagnostic, and review-intake verifier. All workbooks remain blank. No task data, model outputs, or confirmation/test rows were created or opened.
- **D:** **PASS amendment mechanics; overall gate remains FAIL.** R9 had 208 registry errors; r10 has 207. Exact error-list comparison confirms the sole removed error is the L020-D surface-order mismatch; every remaining error is unchanged. Review intake remains `NOT_READY_REVIEW_INCOMPLETE_OR_MISALIGNED`: all five required semantic fields and nine required trigger/tag fields are blank on 140 rows each, and all 66 overlap adjudications are blank. Registry status remains draft and the generator remains forbidden.
- **C:** Validator agreement confirms metadata consistency only. It cannot establish that the sentence has the intended entailment, is natural, avoids extra edges, or has adequate trigger coverage. PR #1 review history contains no independent human review; no reviewer was contacted.
- **U:** Structural comparison is exact. Human semantics, reviewer independence/conflict, resource gate, corpus generation, model fit, accuracy, H1/H2/H3, and efficiency remain untested.

## Reproduction

From repository root at the frozen clean commit:

```bash
python scripts/verify_faustus_r75_template_registry.py experiments/faustus_r75/template_registry_candidate_v8_r10.json
python scripts/audit_faustus_r75_registry_completeness.py experiments/faustus_r75/template_registry_candidate_v8_r10.json --csv /tmp/r75-r10-completeness.csv
python scripts/verify_faustus_r75_review_intake.py --semantic research/R75_CANDIDATE_V8_R10_REVIEW_WORKBOOK.csv --metadata research/R75_CANDIDATE_V8_R10_TRIGGER_TAG_WORKSHEET.csv --registry experiments/faustus_r75/template_registry_candidate_v8_r10.json
```

The first and third commands intentionally exit nonzero while the independent review packet is blank. The generated candidate itself was rebuilt in a temporary worktree at builder commit `dfc3a4c` and matched byte-for-byte, SHA-256 `153f6aa87ce5a2bae91d1cd044cf170aa8d6bd5a729ceeb398905814dd3458be`; see `candidate_rebuild.json`. The exact candidate hash and blank worksheets are bound in [the r10 packet](../../research/R75_CANDIDATE_V8_R10_REVIEW_PACKET.md). The r9 gate failure is preserved in [attempt001](../r75_v8r9_review_gate_20261226_attempt001/README.md).

Overall goal remains ACTIVE / NOT COMPLETE.
