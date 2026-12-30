# MiniLM target-in-context feature resource preflight

Date: 2026-12-10. Status before weight access: **PREREGISTERED_SYNTHETIC_ONLY**.

## H / T / D / C / U

- **H:** The frozen MiniLM encoder adds measurable CPU/memory cost to the contextual lexical feature route; five-seed logistic head costs alone materially understate the H1 compute budget.
- **T:** At the exact model revision `sentence-transformers/all-MiniLM-L6-v2@1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, extract one target-in-context vector from each synthetic context. Use fast-tokenizer character offsets; average the last hidden state over subword tokens overlapping the exact unique target span, and reject missing/repeated targets. Form each directed pair vector by concatenating left and right 384-dimensional target vectors (768 features). Measure CPU-only batches 1/8/32 on 192 contexts per size, cold model load, warm throughput, peak RSS, serialized model bytes, and a five-seed 12,000-pair synthetic feature cache (24,000 context vectors; 768-d pair rows) plus logistic heads. Use deterministic synthetic contexts and targets; no WHiC/FraCaS/WordNet payload.
- **D:** This is a resource profile only. Pass means the pinned files hash correctly, feature vectors have the expected finite 384 dimensions, pair vectors have 768 dimensions, all requested batches complete, and five synthetic head fits complete. Record timing as observations with no accuracy claim. Do not treat a throughput projection as H1/H2 evidence.
- **C:** Synthetic target/context text and lengths differ from WHiC; weights may have seen similar text during pretraining; the dependency stack, processor and hardware affect performance. One CPU backend does not establish architecture-specific efficiency.
- **U:** No data size, real context distribution, actual WHiC feature cache, training-data filtering, static WordNet route, full inference accuracy, H1/H2/H3, energy, or end-to-end NatLog coverage is measured.

## Model asset gate

The Hub metadata endpoint was checked before the run: exact commit `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, Apache-2.0, `model.safetensors` size 90,868,376 bytes and LFS SHA-256 `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db`. The weight may be fetched only if the downloaded bytes match both the declared size and SHA-256. Keep weights outside the repository and do not access dataset payloads.

The selected representation is frozen for this profile: unique exact target span, mean of its last-layer subword vectors, and ordered concatenation `(left, right)`. Other pooling or pair-combination choices require a new pre-fit amendment.
