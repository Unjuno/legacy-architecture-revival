# Route- and Q-cell-aware prediction replay, r2

Date: 2026-12-08. Status: **PASS_MECHANICS_ONLY**.

The prior verifier keyed only by world/query and could not represent the registered paired routes and overlapping Q cells. Amendment 008A and implementation audit 003 freeze the corrected schema. The verifier now distinguishes `(world_id, route, cell, query_id)`, constructs expected query coverage for the registered route/Q schedule, and reports accuracy by route, cell, seed, partition, and graph scale.

The temporary fixture passes a two-route paired query and all overlapping E/G Q cells on a 16-entity world: 42 expected rows for Q={1,4,16}. It also confirms wrong answers are scored as model errors while duplicate/missing/unknown rows and corrupted gold proof records fail replay. No registered examples, labels, model weights, or model outputs were used.

This is only saved-output mechanics. The exact route list and data hashes must be bound into the eventual run manifest; the independent hierarchical bootstrap and gate adjudicator, integrated runner, and registered data evaluation remain outstanding.

Reproduce from the repository root:

```bash
python -m py_compile scripts/verify_controlled_property_predictions.py scripts/mechanics_controlled_property_prediction_replay.py
python scripts/mechanics_controlled_property_prediction_replay.py
```
