# WinoGrande R44/R45 dependency-metric parity audit

**R46 resolves the count mismatch as an implementation mismatch; R44 reproduces exactly.** This aggregate-only audit used the official debiased train JSONL, ignored inline answers and requested no label, dev or test members.

## Findings

- The R44 method reproduces its archived counts exactly: 7,241 one-root eligible rows, with 7,167 having both option paths, 72 one path and 2 neither. The R44 result is reproducible and its frozen gate remains **FAIL_OR_UNCERTAIN**.
- On those same 7,241 eligible rows, the R45 character-offset mapping yields 6,783 both-path, 369 one-path and 89 neither. Across all 9,248 rows it yields 6,826 / 406 / 2,016. Thus the prior apparent inequality was a real difference in candidate-span operationalization, not a change in parser or source population.
- The R44 and R45 spaCy-token-sequence methods produce the same number of option-span occurrences (18,498 vs. 18,498). The raw-character mapper finds 17,944 occurrences and maps all 17,944 to tokens. R44-vs-character mapping has the same span-presence result in 17,889 of 18,496 option slots; R44 finds a path where R45 does not in 489 option slots, while R45 finds a path where R44 does not in 20. On shared successful paths, shortest distances agree in 14,038 cases; no unequal distances were observed when both methods found a path.
- This localizes the count gap to the span-finding/mapping definitions. It does **not** identify every text/tokenization pattern causing those differences, establish which candidate span method is semantically correct, or validate a graph schema. The archived R44 and R45 outputs remain intact; neither should be silently substituted for the other.

## H/T/D/C/U adjudication

- **H:** Confirmed as an implementation-metric mismatch: both procedures were not equivalent even on identical source rows. R44's original count is reproduced.
- **T:** Same pinned parser and train source; R44 token-sequence spans and R45 raw-character spans independently recomputed in one row pass; aggregate counters only.
- **D:** Parity portion passes: exact R44 reproduction and aggregate explanation of the differing path totals. This is not a candidate-feasibility pass.
- **C:** Span-mapping differences may include tokenization normalization, punctuation overlap or repeated mention/head handling. Neither count is a semantic graph-quality measure.
- **U:** Root cause at individual token/span level remains unresolved; no row-level output was retained. No prediction, H1/H2/H3, latency or historical-causation claim.

## Reproduction and limits

Runner: `scripts/audit_winogrande_dependency_parity.py`; plan: [`R46`](../../research/R46_WINOGRANDE_DEPENDENCY_PARITY_AUDIT.md). The runner verifies the train member hash and spaCy/model pins. It saves aggregate counts, request ranges and hashes only; it does not save text or IDs.

```bash
.venv-r40/bin/python scripts/audit_winogrande_dependency_parity.py --output results/winogrande_dependency_parity_20261205_r1/profile.json
(cd results/winogrande_dependency_parity_20261205_r1 && sha256sum -c SHA256SUMS)
```

Attempts 1–3 and their script corrections are preserved in subdirectories. The follow-up R47 aggregate diagnostic is at [`span disagreement report`](../winogrande_span_disagreement_20261205_r1/README.md). Next: decide whether the frozen syntax matcher and sentence-local graph are adequate enough to justify a source-grounded schema; otherwise park this task before any dev/test access. Baseline adequacy and full-path cost plan are still required.
