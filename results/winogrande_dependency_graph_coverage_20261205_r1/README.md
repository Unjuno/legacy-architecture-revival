# WinoGrande dependency-graph coverage screen

**FAIL_OR_UNCERTAIN under the preregistered source-coverage gate.** This train-only screen uses the pinned spaCy `en_core_web_sm` dependency parser over the original underscore sentences. It does not use labels, fit a model, make predictions, or access dev/test.

## Protocol and outcome

R44 preregistered two conditions: (1) at least 95% of rows have one blank connected to a valid dependency tree; (2) at least 80% have paths from the blank to both option mention heads. The aggregate profile reports:

- 9,248/9,248 rows have exactly one token `_`.
- 7,241/9,248 (78.30%) pass the implementation's single-root dependency-tree check.
- 7,167/9,248 (77.50%) have a dependency path from the blank to exact mention heads for both options.
- 72 rows have one option path; 2 have neither. Many additional rows fail the single-root tree gate before path calculation.
- spaCy labels the blank token as PRON in 4,852 rows and NOUN in 3,731; its dependency labels are mostly `nsubj` (7,477) and `pobj` (543), with the remaining counts in `profile.json`.

The registered combined gate **fails**. This rejects the current single-root/exact-mention syntax-graph operationalization as ready for dev evaluation. It does not reject marker passing or the WinoGrande candidate: the parser may produce a multi-root document, option spans may tokenize differently than the exact lexical matcher, and a graph may legitimately connect across sentence components. These are alternatives requiring an additive diagnostic, not reasons to revise this result after the fact.

## Reproducibility and resource scope

The R44 plan and runner were committed before train parsing. The runner verifies the installed spaCy/model versions and model-tree digest, fetches only the official `train_debiased.jsonl` member, parses it in memory, and writes aggregate counts only. The separate label file was not requested; dev/test payloads were not requested. No text or identifiers were saved. Exact HTTP ranges and train-member hash appear in [`profile.json`](profile.json). Environment, model and source hashes appear in [`metadata.json`](metadata.json).

Reproduce from repository root:

```bash
.venv-r40/bin/python scripts/audit_winogrande_dependency_coverage.py --output results/winogrande_dependency_graph_coverage_20261205_r1/profile.json
(cd results/winogrande_dependency_graph_coverage_20261205_r1 && sha256sum -c SHA256SUMS)
```

## Next step

R45 and R46 are complete and archived separately. R45 found complete blank-to-own-sentence-root connectivity but exposed a difference between spaCy-token-sequence and raw-character option span methods. R46 exactly reproduces this report's R44 counts and confirms the method mismatch; it does not change this frozen gate or claim semantic adequacy. Next: R47 should classify span disagreements with aggregate-only diagnostics before deciding whether to redesign or park the route. Dev/test remain unopened.
