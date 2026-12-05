# WinoGrande R48 tokenizer mismatch audit

**Aggregate accounting PASS; exact text-pattern attribution remains open.** This train-only run uses the pinned spaCy parser and reads no answer labels, dev or test. It writes only aggregate counters.

## Findings

- The 583 sequence-only intervals and 29 raw-only intervals from R47 are fully categorized by source-slice lexical comparison.
- Of the 583 sequence-only intervals, 579 are one-token candidates whose isolated source substring lexes exactly to the expected option token, yet the full-sentence raw matcher finds no matching occurrence. Three more lex exactly but occur at another raw interval; one has a source-slice token-count mismatch and another raw occurrence elsewhere.
- 582/583 sequence-only intervals have parser token surfaces that lex exactly to the option; 579 are owned by one parser token. The discrepancy therefore involves whole-sentence lexical boundaries/context: tokenizing the isolated slice produces a boundary that the full sentence tokenization does not. This is consistent with a parser split inside a larger raw token, but R48 did not classify the surrounding raw token form and does not assert a specific cause such as contractions.
- All 29 raw-only intervals project to parser token surfaces with a different lexical token count than the option. This indicates a reciprocal parser-vs-raw segmentation mismatch.
- The results account for disagreement behavior but do not decide which mention matching rule is source-faithful or semantically correct. R44 stays exactly reproducible and its frozen coverage gate remains **FAIL_OR_UNCERTAIN**.

## H/T/D/C/U

- **H:** Partially supported: the mismatch is due to context-sensitive segmentation/boundaries rather than broad character-offset loss.
- **T:** Same official train member and pinned parser; compare spaCy token sequence spans against raw lexical spans and classify isolated source slices; no row-level outputs.
- **D:** Accounting criterion met: all 583/29 interval classes are categorized and totals reproduce R47.
- **C:** Isolated slices reset lexical boundaries; the categories do not identify the surrounding source token or semantic role.
- **U:** Exact surface patterns, repeated occurrences and candidate correctness remain unknown. No prediction, H1/H2/H3, runtime or historical-causation evidence.

## Reproduction

Runner: `scripts/audit_winogrande_tokenizer_mismatch.py`; protocol: [`R48`](../../research/R48_WINOGRANDE_TOKENIZER_MISMATCH_AUDIT.md). No text or IDs are saved.

```bash
.venv-r40/bin/python scripts/audit_winogrande_tokenizer_mismatch.py --output results/winogrande_tokenizer_mismatch_20261205_r1/profile.json
(cd results/winogrande_tokenizer_mismatch_20261205_r1 && sha256sum -c SHA256SUMS)
```

R49 completed the aggregate boundary analysis: 578/583 sequence-only intervals lie inside one larger whole-sentence raw token, and the remaining five overlap multiple raw tokens. The direct syntax-graph route remains below its frozen coverage gate and is parked before dev/test. See [R49](../winogrande_raw_token_boundary_20261205_r1/README.md).
