# R75 preregistration amendment 004 — pinned encoder padding policy

Registered 2026-12-06 after a data-free runtime input-shape sensitivity check and before any new R75 candidate text, corpus data, or model outputs are created. Status: **PREREGISTERED / PRE-DATA**. This amendment freezes a tokenizer execution detail for B; it changes no hypotheses, label definitions, sample totals, model artifacts, seeds, numeric gates, bootstrap, split allocation, or study endpoint.

## Frozen B tokenization behavior

- Use the immutable ONNX and tokenizer assets in the R18 model manifest, with the R75 dependency lock.
- Preserve the tokenizer JSON's registered fixed right-padding length 128 and max truncation length 128. Do not call `no_padding()` or change tokenizer padding configuration in the primary B route.
- Use the attention mask for mean pooling and the registered R75 implementation must record tokenizer configuration, exact input sequence lengths, active token lengths, and all tokenization/encoder time in the complete B path.
- Any later change to padding, batching, pooling, normalization, or model artifact must be registered before data/model evaluation; it is not an unreported speed optimization.

## Basis and limits

The data-free [runtime audit r2](../results/r75_runtime_readiness_20261206_r2/README.md) used one neutral, non-R75 sentence. Its 13 active tokens were identical under static and dynamic tokenization. A batch-1 run of the pinned quantized ONNX produced pooled-output cosine similarity 0.99311197 (maximum absolute difference 0.08533) between sequence lengths 128 and 13. Manually right-padding the same active tokens to length 128 reproduced the static output exactly. This single-input smoke comparison shows that changing sequence shape can change this quantized encoder's numerical representation; it does not measure task accuracy, establish an acceptable embedding tolerance, or justify either implementation as generally superior.

Therefore, the pre-existing artifact configuration is kept fixed for the primary route so text inputs map to the preflighted representation path. Static padding adds masked token positions and must be counted in latency and compute; R75 itself has no speed PASS threshold and this amendment does not assert an efficiency result. H1, H2, and H3 remain independent; no R75 examples, fitted heads, or evaluation rows existed at registration. The overall Legacy Architecture Revival objective remains **ACTIVE**.
