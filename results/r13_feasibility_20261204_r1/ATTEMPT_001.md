# R13 validation runner attempt 001

**Status: INVALID_MARKER_PREPROCESSING; NO CANDIDATE METRICS.** The frozen runner loaded the pinned tokenizer/checkpoint, then stopped at the first feature batch because the tokenizer did not emit the designated target/reference marker IDs. No features were written, no logistic heads were fitted, and no validation predictions or scores were produced. The saved attempt metadata and failure record are in this directory.

The tokenizer vocabulary contains [unused0] and [unused1] as IDs 1 and 2, but default fast-tokenizer behavior split their surface forms into punctuation and wordpieces. The input guard correctly caught the problem before fitting. A focused tokenizer inspection confirmed that registering these existing IDs as additional special tokens preserves vocabulary size 30,522 and makes each marker atomic. The amended runner now does that and explicitly checks the model embedding table size remains unchanged; the correction is committed before a fresh candidate attempt.

This is an implementation/preprocessing failure, not an H1 or model candidate result. No official StepGame data and no R13 test data were accessed.
