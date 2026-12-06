# R68 marker-passing versus MLP H3

**Status: CONFIRMATION FAIL on the registered family criterion.** Accuracy was tied at 100% across all nine cells, and the marker table was smaller and used less peak RSS. Its full-path speed advantage was only 1.235–1.289×, below the preregistered 2× threshold. See [confirmatory report](REPORT.md).

## Protocol and data

R68 compares the R67-frozen extracted 16-rule marker-passing executor against a 5,569-parameter MLP on three fresh balanced, nonrecursive one-step programs (6713, 6733, 6761). The MLP receives 16 directed two-edge-path indicators plus four query-relation bits; path-feature construction is timed as part of its route. It was adequate at 100% on every development split, as were all compiled tables; query-marked teachers scored 99.880–99.992%. Independent train/dev and confirmation data audits passed with zero errors. Full outputs, checkpoints, hashes, failures, and attempt records are preserved in this directory.

The point estimate and confidence gates passed: marker and MLP both answered every confirmation query correctly, with paired cluster-bootstrap CIs [0, 0] pp. Size and RSS gates also passed: 498-byte marker tables versus 24,998-byte MLP checkpoints; approximately 47 MiB marker RSS versus 202 MiB MLP RSS. The 2× speed gate failed on every cell. The frozen adjudicator therefore reports R68 H3 FAIL. No post-hoc threshold change was made.

## Research limits and next work

This rejects a ≥2× speed claim for the current marker/MLP comparison at eight queries per graph. It does not reject the storage/memory advantage or the wider research program. A likely workload condition is query density: closure is shared across queries in marker passing, while the MLP computes path features for each query. Next test fresh graphs with varied queries per graph under a separately preregistered scaling study. R68 remains synthetic and one-step; it does not cover natural language, recursion, OOD semantics, other hardware, energy, or historical causes.

See [protocol](../../research/R68_CLASSICAL_VS_MLP_H3_PREREGISTRATION.md), [source hashes](../../research/R68_SOURCE_SHA256SUMS.txt), `TRAINING_DEV_SHA256SUMS.txt`, and `CONFIRMATION_DATA_SHA256SUMS.txt`.
