# R73 amendment 001: frozen student artifact provenance

This note records a pre-validation implementation check. The three Task 3 C checkpoints are 40,445 bytes with SHA-256:

- Seed 4101: `8f9fca5ee733878bd32a78ceba2e2ae4448a43dcae73323a5299010003e30a79`
- Seed 4102: `0f7549b9c1fe07f0533e8b21e207e1973e626bfaba7a45b49312882ede1061e2`
- Seed 4103: `d063f92ec6bf16cd3cb0a987692f5a8fb73f9941d4a4e431d377010e04ee893c`

A metadata-only pickle inspection confirmed their `EventStudent` type, fitted flag, and stored fit diagnostics. This read occurred under the workspace's default Python 3.12.14/scikit-learn 1.8.0 environment and emitted the expected scikit-learn 1.6.1-to-1.8.0 persistence warnings. No estimator prediction/transform method was invoked, no bytes were rewritten, and no Task 2 data were opened. All R73 inference and independent replay must run in the R40 pinned environment, including scikit-learn 1.6.1; a checkpoint load warning or incompatibility there is a preserved R73 failure, not grounds to resave/retrain.
