# R81 line-IR proposal: independent source review packet 001

Review status: **PENDING; NO ATTESTATION RECEIVED; NO DATA GENERATION AUTHORIZED.**

## Immutable review target

Review the repository tree at commit:

```text
f2d91176efa79bb7a1fb67c19857106a3a82cb4b
```

This was a clean committed tree when prepared. The review packet is added afterward; it does not change the target commit. If the reviewed commit cannot be checked out exactly or any listed file hash differs, stop and request a new packet. Do not review the moving branch head as a substitute.

| File | SHA-256 |
|---|---|
| `experiments/r81_typed_ir/line_grammar_prototype.py` | `3d50096dfa9c288f6566dd50effc9b5d4243c8e88581b4bd12803336d8ef57fc` |
| `scripts/audit_r81_line_grammar_prototype.py` | `cfa23fedf1500f1cbf01dd1c2f08dcf7b31d0e56701b23131594c725f93e87ea` |
| `research/R81_LINE_IR_AMENDMENT_DRAFT_001.md` | `ca3c0082d99f423675c3a3887a700febfc99b1dd11024ae4ff97c1ad813a8c00` |
| `results/r81_line_grammar_prototype_20261208_r1/audit.json` | `65f2345bb7cf2dc8625917eeabf816e550a5b1ba7ed5d0f46bc19e125ff06572` |

## Scope and review questions

This is an independent source/mechanics review of a *proposed* successor format after R81 attempt 001 failed because JSON braces became tokenizer `<unk>` tokens. It is not an approval of the model, H1 hypothesis, original R81 corpus, data generation, training, inference, or confirmation. Please inspect the source at the exact commit and answer each item with `PASS`, `FAIL`, or `UNCERTAIN`, plus a concise rationale and file/line reference.

1. **Target is lossless and unambiguous.** Can the QE and CPT line grammar represent every registered record field without ambiguity? Are empty evidence and zero parents distinct and well-defined? Are terminal markers and field boundaries sufficient to reject truncation and extra output?
2. **Parser is fail-closed.** Does it reject unknown aliases, duplicate aliases, query/evidence overlap, child-as-parent, invalid states/probabilities, too many parents, missing markers, malformed token counts, non-canonical ordering and trailing tokens? Are there malformed strings accepted by mistake?
3. **Canonical order is correct.** Does the grammar require QE evidence and CPT parents in the input schema's node order? Does this match the generator's construction order, and can the order be determined without gold labels or evaluator access?
4. **Serializer/parser round-trip is meaningful.** Do the 824 enumerated IRs cover the stated finite domain (216 QE and 608 CPT) without accidental omissions or duplicates? Are probability formatting and type conversion safe?
5. **Tokenizer check is valid.** Does the pinned tokenizer revision and exact decode procedure match the registered FLAN-T5-small tokenizer? Are the `<unk>` and exact-string-round-trip checks correctly implemented?
6. **Negative probes are adequate.** Are the seven malformed targets actually invalid under the written grammar? Which additional negative cases should be included before considering a successor freeze?
7. **No data leakage/overclaim.** Does this remain a mechanics-only result? Does the report correctly avoid claims about learned validity, accuracy, H1/H2/H3, efficiency, natural language, or historical causation?
8. **Semantic review readiness.** Does the draft specify enough for a later reviewer to check R81's controlled English templates against CPT/QE meaning, including negation/value direction, without opening prior evaluation labels or generating a new corpus?
9. **Resource and reproducibility concerns.** Are commands, model revision, artifact boundary, and the independent reproduction instructions sufficient? Identify any implicit network, package, or CPU assumptions.

## Reproduction command

From the repository root, on the exact source commit, with the R81 pinned environment and the exact model revision available locally:

```bash
python scripts/audit_r81_line_grammar_prototype.py \
  --output /tmp/r81_line_grammar_review_replay.json
```

Expected summary: `PASS_DATA_FREE_MECHANICS`, 824 cases (216 QE, 608 CPT), maximum length 23 tokens, zero errors, and seven malformed targets rejected. Compare the full JSON output with the checked-in audit report after accounting for any intentionally environment-specific fields. Do not fetch or inspect any R81 registered corpus, regenerate fit/dev/confirmation data, train/invoke a model, or modify the proposal while reviewing.

## Reviewer attestation template

Return a signed or otherwise verifiable statement containing:

```text
reviewed_commit: f2d91176efa79bb7a1fb67c19857106a3a82cb4b
reviewer_name_or_verifiable_identity:
reviewer_role_and_relevant_expertise:
relationship_to_author/project:
conflicts_or_independence_statement:
review_date_utc:
source_file_hashes_verified: yes/no
reproduction_command_and_environment:
reproduction_result:
itemized_review_answers_1_to_9:
findings_with_severity_and_locations:
overall_disposition: PASS / REVISE / FAIL / UNCERTAIN
data_generation_authorized_by_this_review: no
```

Do not send credentials or private personal information. A review is not independent solely because it is signed by a second account; identity, role, conflict, exact commit and substantive findings must be validated. Any change to a reviewed source file voids the review and requires a fresh exact-commit packet. Even a passing review only clears this source/mechanics checkpoint: the project must then create an additive preregistered amendment and a new clean freeze with all data-generation safeguards before a successor corpus may be generated. No review in this packet authorizes H1 confirmation access.
