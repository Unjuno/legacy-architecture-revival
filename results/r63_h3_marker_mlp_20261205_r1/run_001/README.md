# R63 H3 run 001 — comparator inadequacy

- Status: H3 NOT_RUN, independently replayed with PASS and zero errors.
- The registered 20% train-held-out MLP adequacy gate failed: mean query accuracy 48.500%; seed 11 48.229%, seed 23 49.167%, seed 37 48.104%, below the fixed 95% mean / 90% per-seed floor.
- No confirmation predictions, accuracy, or serving timing were produced. The gate models and train-only metrics are preserved.
- Process limitation: the runner loaded and encoded the confirmation rows and labels in memory before completing the gate, although it did not use these values for training, gate decisions, or predictions. This confirmation corpus is retired from any future H3 scoring. A future comparator requires a fresh preregistration and fresh confirmation seed.
- Verifier attempt 001 incorrectly flagged the expected NOT_RUN outcome; see the preserved failure record. Corrected independent replay is in independent_verification.json.


## Train-only gate diagnosis

The saved gate models score 100% on the 80% fit partition for all three seeds but 48.23–49.17% on the held-out partition. The held-out partition contains 2,400 TRUE and 2,400 UNKNOWN labels; model positive predictions are 2,391, 2,314, and 2,355. Across the 48 schema × orientation cells, seed 11 accuracy ranges 35–61%. Thus this fixed MLP memorizes its fit examples and fails to generalize to fresh generated graph rows. The independent diagnostic uses only the registered train split; it does not turn H3 into FAIL and does not authorize use of the retired confirmation corpus. See gate_failure_diagnostic.json and the diagnostic protocol in research/R63_H3_GATE_FAILURE_DIAGNOSTIC.md.
