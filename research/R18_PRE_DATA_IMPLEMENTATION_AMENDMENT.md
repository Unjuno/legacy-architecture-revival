# R18 pre-data implementation amendment

Date: 2026-12-04. This amendment is recorded after the original R18 protocol commit and before implementation, data generation, model download, or evaluation. It supplements the preregistration without changing its hypotheses, templates, data counts, thresholds, or claims.

## Implementation details fixed before data

- The MiniLM output is independently reproduced by the verifier using a separately written tokenizer/ONNX path and compared with the runner's saved normalized embedding matrices (`rtol=1e-5`, `atol=1e-6`).
- The verifier independently refits all three logistic heads from saved embeddings using the registered grouped 90% story samples, then checks coefficients, predictions, parser output, typed graph, path answers, and summary metrics.
- The validation runner never opens the test JSONL. The test runner requires a passing independent validation audit and verifies that the validation metrics/prediction hashes, source hashes, model-manifest hash, template hash and training-data hash still match.
- Save training/evaluation embedding matrices, fitted head coefficients/intercepts, class-index predictions, per-fact and per-query predictions, and the independent audit report for reproducibility.
- Use `threadpoolctl` to cap BLAS/OpenMP numeric threads at one during logistic fitting, matching ONNX Runtime's one intra-op and one inter-op thread setting.
- Report exact stage times for model downloads, session/tokenizer setup, tokenization, ONNX inference/pooling, head fitting and executor queries. These are feasibility cost observations, not an H3 speed claim.

These details clarify audit and cost collection only. Any discovered implementation defect must be fixed in a new code commit before data generation/evaluation; after generation or outputs are observed, preserve the run and issue a new versioned study rather than changing the protocol silently.
