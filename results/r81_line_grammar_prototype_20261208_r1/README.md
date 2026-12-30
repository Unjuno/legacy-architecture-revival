# R81 proposed line-IR prototype audit r1

Status: **PASS_DATA_FREE_MECHANICS; EXPLORATORY ONLY; PROPOSAL NOT FROZEN.** This report evaluates a proposed tokenizer-safe target grammar on the finite four-alias R81 mechanics domain. It reads no registered corpus, does not invoke/train a model, and does not authorize a successor data run.

## Result

The enumerator generated 824 typed-IR cases: 216 QE records and 608 CPT rows. All 824 line targets parsed back to the exact original typed structure, encoded and decoded exactly with the pinned FLAN-T5-small tokenizer, contained zero `<unk>` tokens, and used at most 23 tokenizer tokens. Seven deliberately malformed targets were rejected, including non-canonical evidence/parent ordering. There were no mismatches.

The enumerable domain uses four aliases (`copper`, `cedar`, `harbor`, `comet`), two truth values, zero through three evidence assignments with the query disjoint, zero through two CPT parents, and the eight probabilities frozen in the R81 design. QE evidence and CPT parent order follow the enumerator's node order; the parser rejects non-canonical order. This finite mechanics check does not establish that a trained model can produce valid or correct outputs.

## Reproduction

```bash
python scripts/audit_r81_line_grammar_prototype.py \
  --output results/r81_line_grammar_prototype_20261208_r1/audit.json
```

The script depends on the exact cached `google/flan-t5-small` tokenizer revision `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab` and the local `transformers==4.46.3` environment. The machine-readable report stores the domain, counts, validation status, limitations and error list.

## H/T/D/C/U

- **H:** This particular explicit grammar is unambiguous and information-preserving on the finite R81 structure domain, and tokenizer-compatible.
- **T:** Exhaustively enumerate the finite IRs, serialize, parse, compare exact structures, and tokenizer-encode/decode; separately probe seven malformed targets.
- **D:** `PASS_DATA_FREE_MECHANICS` for the finite domain. Candidate proceeds only to independent review; no R81 H1 gate is evaluated and no corpus may be generated under this draft.
- **C:** The grammar may merely be easier to emit; model capacity and semantic mapping remain untested. The finite fixtures do not test all future generator outputs or human interpretation.
- **U:** No training, accuracy, confidence intervals, data, full-path runtime, H1/H2/H3 evidence, or independent semantic assessment.

See [the proposed amendment](../../research/R81_LINE_IR_AMENDMENT_DRAFT_001.md) and [implementation](../../experiments/r81_typed_ir/line_grammar_prototype.py).
