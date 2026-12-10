# R104 ordered-pair pooling mechanics, attempt 001

Date: 2026-12-08 UTC  
Status: `PASS_DATA_FREE_MECHANICS_ONLY`; no R104 data/model run.

## H / T / D / C / U

- **H:** R104's surface-order-only marker insertion and offset pooling implementation returns the registered concatenated feature without using gold relation/direction labels, and rejects malformed/missing mentions or marker offsets.
- **T:** Check a hand-calculated synthetic hidden-state fixture; check malformed mention cases; then compare marker-span overlap with the pinned R63 tokenizer's real offsets for one fixed synthetic sentence. Do not run the ONNX encoder or access benchmark rows.
- **D:** PASS if hand-calculated feature values match exactly within `1e-6`, all malformed cases raise, tokenizer marker offsets match the predeclared indices, and no source/target labels enter the helper.
- **C:** One sentence and one tokenizer fixture do not cover every template shape, tokenizer truncation, unexpected marker text, or end-to-end model behavior.
- **U:** This verifies only string substitution, span bookkeeping and pooling-index mechanics; it does not validate semantic templates, representation quality, runtime, or H1/H2/H3.

## Outcome and preserved failures

Final status `PASS_DATA_FREE_MECHANICS_ONLY`. The manual feature vector matched `[7/6, 5/3, 3, 0, 0, 4, 3, -4]`; four four malformed mention cases and a missing marker-offset case were rejected. On tokenizer SHA-256 `be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037`, `[E1]` mapped to token indices 3–6 and `[E2]` to indices 8–11 for the synthetic sentence.

Initial attempts are preserved in this narrative: (1) the script first lacked repo-root import setup; (2) the hand fixture initially expected E2/E1 labels to follow supplied entity argument order rather than mention order; (3) after correcting that, the fixture exposed a real offset bug: replacing an earlier, longer entity shifted the later marker span, which had been stored before the shift; final spans are now re-read from the completed marked sentence; (4) the optional tokenizer block first wrote to `token_report` while the output read `tokenizer_report`; the variable was corrected. These were mechanics-only development failures, not model or research outcomes.

No template manifest, generated task rows, ONNX inference, learned head, development score, or confirmation score exists. R104 remains `PREREGISTERED_DESIGN_ONLY`; next gate is authoring and auditing the new manifest/generator before any split generation. R63 splits remain closed. See the [R104 preregistration](../../research/R104_ROLE_AWARE_POOLING_H1_PREREGISTRATION.md).
