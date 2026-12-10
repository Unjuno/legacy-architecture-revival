# R81 line-IR boundary audit r2

Status: **PASS_DATA_FREE_MECHANICS; EXPLORATORY ONLY; NO DATA AUTHORITY.** This is a new append-only audit after review-packet preparation found that the r1 parser accepted an omitted `NONE` token as a zero-parent CPT. R1 remains preserved at its original path and commit. R2 fixes this parser ambiguity and adds it as an explicit malformed-output probe.

## Result

All 824 enumerated typed structures (216 QE and 608 CPT) serialize and parse back exactly; all targets round-trip through the pinned FLAN-T5-small tokenizer with zero `<unk>` and maximum length 23 tokens. All eight malformed targets are rejected, including (a) empty CPT parent field without explicit `NONE`, (b) duplicate/overlapping aliases, (c) invalid truth state/probability, and (d) non-canonical evidence or parent order. The audit has zero errors.

The omitted-`NONE` condition is a parser-contract issue, not a learned-model failure. The r1 result is preserved as a valid result for its then-current seven-probe code, but its review packet is superseded because its reviewed source did not meet the written grammar. The corrected implementation now requires either explicit `NONE` or at least one complete parent pair.

## Reproduction

```bash
python scripts/audit_r81_line_grammar_prototype.py \
  --output results/r81_line_grammar_prototype_20261208_r2/audit.json
```

Model/tokenizer revision: `google/flan-t5-small`, `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`; Transformers 4.46.3. No registered R81 data was read, and no model inference or training was run.

## H/T/D/C/U

- **H:** The corrected parser rejects an empty parent field and remains information-preserving/tokenizer-compatible on the finite typed-IR domain.
- **T:** Re-run the finite enumeration and eight negative probes with the pinned tokenizer; preserve the report under a new r2 path.
- **D:** `PASS_DATA_FREE_MECHANICS` for this finite domain only. This does not count as independent source review or H1/H2/H3 evidence. A new exact-commit review packet must bind the corrected tree. No corpus/model operation authorized.
- **C:** The grammar may be easy to learn because it is constrained; the audit does not estimate learned decoding behavior. Other parser bugs may remain.
- **U:** No natural-language judgment, training, accuracy, confidence interval, efficiency, or confirmation result.

See [review packet 001 supersession note](../../research/R81_LINE_IR_REVIEW_PACKET_001_ADDENDUM.md) and the [R81 draft](../../research/R81_LINE_IR_AMENDMENT_DRAFT_001.md).
