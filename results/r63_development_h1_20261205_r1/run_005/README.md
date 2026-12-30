# R63 H1 run 005 — score reproducibility attempt

Scores reproduced; independent replay passes with zero mismatches; H1 FAIL. Predictions are byte-identical to runs 004 and 006 (SHA-256 `675a6418b2f2031f1138a428753113f81aae1620242ed8a0dc167f072ceeed48`). Descriptive timing failed with `KeyError('wv')` because the dispatcher passed the combined map instead of selected model components. No timing values were produced. Preserve this failed timing attempt; run 006 corrects dispatch and is authoritative.
