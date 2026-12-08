# R81 line-IR proposal: independent source review packet 002

Review status: **PENDING; NO ATTESTATION RECEIVED; NO DATA GENERATION AUTHORIZED.** This packet supersedes packet 001, which targeted the earlier parser and was withdrawn after a missing-parent-form defect was found. See the [packet 001 supersession record](R81_LINE_IR_REVIEW_PACKET_001_ADDENDUM.md). No independent review was received on packet 001.

## Immutable review target

Review the repository tree at commit:

```text
eae33d53fb56439be7446965b5349b02b7a8f5ed
```

This source commit was clean when packet 002 was prepared. The packet is added in a later commit and does not change the target tree. If the commit or any listed file hash differs, stop and request a new packet. Do not substitute the moving branch head.

| File | SHA-256 |
|---|---|
| `experiments/r81_typed_ir/line_grammar_prototype.py` | `3bba48c764e68cb2bbcef2f25a0545943b6b1e81023db3423b5616de1f89f0a6` |
| `scripts/audit_r81_line_grammar_prototype.py` | `cd06097447032dd6e214e52ce20cf0ba74102270496bc187f80f0b45042ce357` |
| `research/R81_LINE_IR_AMENDMENT_DRAFT_001.md` | `e671102465d14d4ef06b0678813b0ea8825ee2dceef37c92b448e72784b9ee1a` |
| `research/R81_LINE_IR_REVIEW_PACKET_001_ADDENDUM.md` | `2fe7fe1f96a7939f39f65fc6a19d8f3cda8794187adbd8cf1575a3e98773cb30` |
| `results/r81_line_grammar_prototype_20261208_r2/audit.json` | `afb576c7ba257314b331a6798c1e76544a0593dda2756e920dd4c31c0ea90502` |

## Scope and questions

This is an independent source/mechanics review of a **proposal**, not approval of any R81 data generation, model run, confirmation, or H1/H2/H3 result. Please inspect the exact commit and answer each item `PASS`, `FAIL`, or `UNCERTAIN` with a concise rationale and source location.

1. **Losslessness and boundary clarity:** Does the QE/CPT line grammar represent all stated fields without ambiguity? Are zero evidence and zero parents represented distinctly? Is `NONE` mandatory for a zero-parent CPT, and are omitted parent data rejected?
2. **Fail-closed parser:** Does the corrected parser reject unknown/duplicate aliases, query/evidence overlap, child-as-parent, invalid values/probabilities, overlong parent lists, missing markers, malformed pairs, empty parent field, non-canonical ordering, truncation, and trailing tokens? What accepted malformed string remains?
3. **Canonical ordering:** Do QE evidence and CPT parents follow input schema node order? Is this order provided without gold labels, and does the task generator use the same order?
4. **Finite-domain enumeration:** Does the 824-case enumerator cover every combination stated in the draft (216 QE, 608 CPT), with no duplicate or omitted structures? Are probabilities and float-to-string conversions stable?
5. **Tokenizer validity:** Does the pinned model revision and encode/decode procedure match the R81 tokenizer? Do all targets avoid `<unk>` and round-trip exactly?
6. **Negative probes:** Are all eight malformed probes genuinely invalid under the written grammar, including the empty-parent case? Are additional high-value cases missing?
7. **Result boundary:** Is the result correctly limited to finite mechanics/tokenizer compatibility, with no claims about training, accuracy, efficiency, attention-free serving, natural language, H1/H2/H3, or historical causation?
8. **Semantic review readiness:** Does the draft plus current R81 source give a later human enough information to inspect controlled English against CPT/QE direction and truth values without opening evaluation labels or generating data?
9. **Reproduction and resources:** Are exact source revision, paths, tokenizer revision, command, runtime assumptions, and independent reproduction expectations sufficient?

## Reproduction

At the exact source commit, with Transformers 4.46.3 and the pinned tokenizer revision available locally:

```bash
python scripts/audit_r81_line_grammar_prototype.py \
  --output /tmp/r81_line_grammar_review_replay.json
```

Expected: `PASS_DATA_FREE_MECHANICS`; 824 cases (216 QE, 608 CPT); max length 23 tokens; zero errors; all eight malformed probes rejected. Compare to `results/r81_line_grammar_prototype_20261208_r2/audit.json`. Do not access registered data, generate any split, train/invoke a model, or modify the proposed grammar during review.

## Attestation template

```text
reviewed_commit: eae33d53fb56439be7446965b5349b02b7a8f5ed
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

The review must be attributable to an independent person with appropriate expertise. Validate identity, role, conflicts, hashes, and substantive findings before recording it. A passing packet only clears this source/mechanics review; a new clean protocol freeze and all other prerequisites remain necessary before fresh development data. It never authorizes confirmation access.
