# R151 first attempt — no scores

At feabb71 the first dense update promoted the XOR to int64, which NumPy refused to accumulate into uint8 under same_kind casting. No rows written. The verifier rejected the incomplete block. Cast each binary response to Python int to retain uint8 arithmetic, safe for 24 calls. No protocol change. See [retry](../r151b/README.md).
