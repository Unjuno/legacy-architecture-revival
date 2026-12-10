# NatLog provider adapter amendment008: shared directional features

Date: 2026-12-10. Status before execution: **DATA-FREE MECHANICS OPTIMIZATION; NO WHiC/FraCaS ROWS OR MODEL WEIGHTS.**

## Motivation

`DirectionalHead.__call__` queried the same ordered contexts once forward and once reversed, re-encoding both MiniLM contexts twice. The reverse ordered feature is exactly the concatenation of the same two target vectors in the opposite order. Likewise, TF-IDF can transform both ordered pair documents in one sparse batch. Reuse the representation within a single request without changing feature values or classifier predictions.

## H / T / D / C / U

- **H:** For the same fitted classifier and fixed pair features, a batched forward/reverse prediction produces the same two decisions as separate directional calls while performing one feature extraction / one vectorizer transform.
- **T:** Use authored in-memory contexts and deterministic toy encoders/vectorizers. Compare batched evidence to a slow two-call reference for one-positive, reverse-only, both-positive and neither-positive outcomes. Assert exactly one MiniLM feature extraction invocation and one two-document TF-IDF transform invocation per provider request. No real model weights, corpus rows or WordNet files.
- **D:** Pass requires exact evidence parity for all four directional truth patterns, ordered/swapped feature parity, and one shared extraction/transform call.
- **C:** The stub cannot measure real tokenizer/encoder cost or full executor speed; optimizing may shift rather than reduce total runtime elsewhere.
- **U:** No quality, coverage, H1/H2/H3, deployment speed or historical-cause result.

Do not alter learned parameters, data, labels, target-location rules or score gates. Overall objective remains **ACTIVE / NOT COMPLETE**.
