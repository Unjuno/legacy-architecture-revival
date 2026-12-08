# R104 generator and independent oracle mechanics, attempt 001

Date: 2026-12-08 UTC  
Status: `PASS_DATA_FREE_GENERATOR_ORACLE_MECHANICS`; no fit corpus written.

## H / T / D / C / U

- **H:** The fit cluster constructor implements Amendment 002's fixed graph/schema/template/ID contract deterministically, and a separately written nested-loop oracle can verify labels without importing generator code.
- **T:** Build in-memory fixtures at cluster indices 0, 1, 23, 24, 47, 48, and 11,999 twice; verify byte-equivalent construction and pass each row to the independent structural/render/one-step answer audit. Do not call the fit file writer.
- **D:** PASS if repeated outputs match, all seven fixture clusters have zero independent-audit errors, each has eight facts and a paired TRUE/UNKNOWN query, and no corpus file is written.
- **C:** Small fixtures cannot validate all 12,000 rows, naturalness, template meaning, trained models, quality, runtime, or memory.
- **U:** The verifier shares the frozen task manifest and relation semantics but uses a separately coded closure algorithm. This is mechanics evidence only.

## Outcome

The fixture passed all seven cluster indices, including both orientation and repetition boundaries. Repeated builds serialized identically. The independent verifier computed closure and query answers using a literal nested-loop join. No dataset file was written, no model/tokenizer inference occurred, and no fit/dev/confirmation score exists.

A first fixture run failed: the constructor recorded template occurrence indices starting at −1. The cause was subtracting one after reading a zero-based counter. The field was corrected to preserve the zero-based counter; the same fixture set then passed. This failure is retained in this report rather than removed from the history.

The in-memory fixture is not the full fit-file audit. After the implementation and independent verifier were committed, the fit-only writer generated 12,000 rows and the full independent audit passed; see [attempt 002](../r104_fit_generation_20261208_attempt002/README.md). A separate one-row ONNX/tokenizer smoke yielded 384-dimensional hidden states and a 1,536-dimensional pair feature with no labels, fitting or scoring; raw report is `onnx_feature_report.json`. This remains mechanics/integrity evidence only. No dev or confirmation rows, H1 scores, or learned model results exist. See [R104 preregistration](../../research/R104_ROLE_AWARE_POOLING_H1_PREREGISTRATION.md) and [Amendment 002](../../research/R104_ROLE_AWARE_POOLING_AMENDMENT_002.md).
