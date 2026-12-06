# Attempt 001: invalid marker preprocessing

Status: **INVALID_PREPROCESSING; no model output or validation metric.** The frozen runner stopped before feature extraction because the fast tokenizer split the existing `[unused0]` and `[unused1]` marker strings rather than returning the intended marker token IDs. The error was `ValueError: missing target/reference marker token`. No features, heads, predictions, or validation scores were produced. The attempt JSON/status files are retained.

The correction registered these existing vocabulary entries as additional special tokens while asserting that tokenizer and model embedding vocabulary sizes remained 30,522. This attempt is an implementation failure only and is excluded from candidate performance conclusions.
