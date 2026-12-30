# WinoGrande R47 span disagreement diagnostic

**Aggregate diagnostic PASS for localization; root cause only partly resolved.** This train-only audit reads the official debiased train JSONL and ignores answers and labels. It does not access dev/test or retain text/IDs.

## Findings

- Across 18,496 option slots, the R44 spaCy-token-sequence matcher yields 18,498 mention spans; the R45 raw-character matcher yields 17,944. All 17,944 raw spans map to parser tokens. The net difference is 554 spans.
- Comparing projected character intervals gives 17,915 exact matches, 583 sequence-only intervals and 29 raw-only intervals (net 554). The raw-to-parser boundary check finds both start and end at parser-token boundaries for 17,943/17,944 mapped spans; one has only a matching start boundary. Character-offset corruption is therefore not the main source of the gap.
- The 1-lexical-token option stratum accounts for 579 of 583 sequence-only intervals and 22 of 29 raw-only intervals. Two-token options contribute 4 sequence-only and 7 raw-only; longer options have no interval mismatch in this aggregate. This localizes the discrepancy to differences between matching option tokens in spaCy's token text and tokenizing the original sentence text, especially for single-token candidates.
- R47 does not identify the exact normalization/tokenization patterns because it deliberately saves no strings or row-level examples. R44 remains reproducible; R45 remains a separate mapping implementation. Neither count establishes semantic graph quality or candidate feasibility.

## H/T/D/C/U

- **H:** Partially supported: span disagreement is concentrated by option length; parser-token boundary projection is almost always well formed.
- **T:** Frozen parser and train source; aggregate-only raw-span and token-sequence comparison.
- **D:** Diagnostic localization criterion met: occurrence difference is completely accounted for by sequence-only minus raw-only intervals (583−29=554), with token-length strata recorded.
- **C:** Differences may arise from spaCy token normalization, tokenization of contractions or special strings, or lexical sequence matching across parser token boundaries. This result does not decide which matcher better reflects valid option mentions.
- **U:** Specific mismatch patterns remain unknown without a separate record-level review. No H1/H2/H3, answer accuracy, speed or historical-failure evidence.

## Reproduction and boundary

Runner: `scripts/audit_winogrande_span_disagreement.py`; preregistration: [`R47`](../../research/R47_WINOGRANDE_SPAN_DISAGREEMENT_DIAGNOSTIC.md). Only aggregate counts, request ranges and hashes are written.

```bash
.venv-r40/bin/python scripts/audit_winogrande_span_disagreement.py --output results/winogrande_span_disagreement_20261205_r1/profile.json
(cd results/winogrande_span_disagreement_20261205_r1 && sha256sum -c SHA256SUMS)
```

Next: decide whether the graph design can use one frozen, source-faithful matching rule and whether its remaining coverage is adequate, before any dev/test access. If exact error-pattern attribution is necessary, preregister a privacy-preserving audit first; do not infer specific tokenization causes from these counts.
