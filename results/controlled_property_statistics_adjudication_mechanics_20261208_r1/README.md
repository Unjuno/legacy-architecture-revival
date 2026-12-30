# Replay-bound statistics adjudication mechanics, r1

This archive records a synthetic implementation check for Amendment 022. It does not contain registered task rows, trained model outcomes, or architecture claims.

## Checks

- A scalar reference agrees with the production builder on 10,000 paired seed-then-world draws for an unequal-query accuracy-difference endpoint and a throughput-ratio endpoint, within `1e-14`.
- The fixture rejects a broken paired-cluster inventory.
- The existing integrated A/B/C/D/E/G/O mechanics bundle has only seed 11. The builder refuses to derive registered intervals and preserves `FAIL: accuracy_coverage_missing:A:all:22`.

The builder requires exact-hash PASS reports for prediction, extraction and timing replay and verifies the raw worlds, predictions, extractions and timing records. This is same-project mechanics evidence; second-person source audit and complete production-run integration remain outstanding.

Reproduce the reference fixture:

```sh
python scripts/mechanics_controlled_property_statistics_adjudication.py
```

Reproduce the deliberate one-seed refusal:

```sh
python scripts/derive_controlled_property_statistics.py \
  --worlds results/controlled_property_integrated_mechanics_20261208_r1/attempt001/worlds.jsonl \
  --predictions results/controlled_property_integrated_mechanics_20261208_r1/attempt001/predictions.jsonl \
  --extractions results/controlled_property_integrated_mechanics_20261208_r1/attempt001/extractions.jsonl \
  --timing-records results/controlled_property_integrated_mechanics_20261208_r1/attempt001/timing_records.jsonl \
  --prediction-replay results/controlled_property_integrated_mechanics_20261208_r1/attempt001/prediction_replay.json \
  --extraction-replay results/controlled_property_integrated_mechanics_20261208_r1/attempt001/extraction_replay.json \
  --timing-replay results/controlled_property_integrated_mechanics_20261208_r1/attempt001/timing_replay.json \
  --partition development --routes A,B,C,D,E,G,O \
  --report /tmp/controlled-property-single-seed-rejection.json
```

Exit status 2 on that deliberate incomplete-scope input is expected.
