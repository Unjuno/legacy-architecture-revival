# Extraction replay mechanics attempt 003

Status: **FAIL_MECHANICS** due to a fixture expectation mismatch. `failed_report.json` is the attempt003 report: the verifier passed exact graph, wrong-edge quality accounting, and malformed-line false-negative cases, while the fixture incorrectly expected `missing_extraction_input` instead of `missing_factwise_items:fixture`.

The directory also retains `mechanics_report.json`, an earlier PASS output from a superseded draft that trusted pre-parsed edge fields and used a two-fact fixture. It is **excluded** from accepted evidence because it did not independently parse raw extraction strings. It is preserved to avoid losing that earlier output. Attempt004 replaces the fixture and verifier contract with raw text for both per-fact and whole-graph routes. No model or registered data was used.
