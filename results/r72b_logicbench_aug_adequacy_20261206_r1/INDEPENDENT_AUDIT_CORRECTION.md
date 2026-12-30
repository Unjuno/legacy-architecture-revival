# Independent audit correction record

The original `independent_verification.json` recomputed the frozen split, row identity, metrics and bootstrap and passed. Reviewing the code against the preregistered artifact-integrity promise found two verification omissions: it did not hash-check the saved model artifact, and the first `SHA256SUMS` listed its own stale digest. No prediction or decision had changed.

A corrective verifier revision was committed after the one-time fit. It now verifies a six-file checksum manifest, reopens the fitted model and replays all validation inputs, and checks saved predictions, split and statistics. The original audit output remains unchanged. The first corrective invocation is retained as `independent_verification_r2.json`; it failed because the verifier compared an internal feature string with the prediction record, which intentionally contains only a hash. The model replay itself matched all 960 labels. The corrected `independent_verification_r3.json` reports PASS, zero errors, 960 predictions, 88.6458% accuracy and the same 86.2971–90.6904% bootstrap interval.

The main `SHA256SUMS` was regenerated without a self-reference and covers the README, bootstrap array, original verifier output, model artifact, prediction rows, and summary. SHA-256 of the retained corrective audit outputs:

- `independent_verification_r2.json`: `489dfbcff64ebf6a26a3c06df32febf3e3b142ad55a306cdceab0aae4515d481`
- `independent_verification_r3.json`: `786817a0c4529c6b153d07c44b15ed1b16c14c8f479117263704b808746d3478`

These are post-fit audit corrections. They do not change the model, split, labels, decision gate, or FAIL_ADEQUACY result. No human-verified evaluation data were opened.
