# Independent prediction replay mechanics, r1

Date: 2026-12-08. Status: **PASS_MECHANICS_ONLY**.

The temporary fixture exercised the independent saved-prediction replay verifier on one hand-authored two-edge world. The valid prediction scored 1/1. A changed prediction was retained as a valid model error and scored 0/1. The verifier rejected a corrupted ordered proof, duplicate prediction, missing prediction, unknown query, and wrong world. Temporary world and prediction JSONL files were deleted when the fixture exited; only aggregate results remain.

This is a software mechanics result, not an H1/H2/H3 experiment. It verifies neither neural output generation nor confidence intervals, hardware cost, speed, memory, or energy. No registered data or labels, pretrained model outputs, external data, or APIs were used. The integrated task runner/scorer, independent statistical adjudicator, and full source audit are still required before generating registered train/development data. Overall research objective remains **ACTIVE / NOT COMPLETE**.

Reproduce from the repository root:

```bash
python -m py_compile scripts/verify_controlled_property_predictions.py scripts/mechanics_controlled_property_prediction_replay.py
python scripts/mechanics_controlled_property_prediction_replay.py
```

The code, design, and report hashes are recorded in `SHA256SUMS`.
