#!/usr/bin/env bash
set -euo pipefail
python scripts/run_controlled_property_o.py \
  --worlds results/controlled_property_h2_runner_mechanics_20261208_r1/attempt003/worlds.jsonl \
  --output-dir /tmp/controlled-property-o-mechanics \
  --mode mechanics-only
python scripts/verify_controlled_property_predictions.py \
  --worlds results/controlled_property_h2_runner_mechanics_20261208_r1/attempt003/worlds.jsonl \
  --predictions /tmp/controlled-property-o-mechanics/predictions.jsonl \
  --report /tmp/controlled-property-o-mechanics/prediction_replay.json --expected-routes O
python scripts/verify_controlled_property_extractions.py \
  --worlds results/controlled_property_h2_runner_mechanics_20261208_r1/attempt003/worlds.jsonl \
  --extractions /tmp/controlled-property-o-mechanics/extractions.jsonl \
  --report /tmp/controlled-property-o-mechanics/extraction_replay.json --expected-routes O
python scripts/verify_controlled_property_timings.py \
  --worlds results/controlled_property_h2_runner_mechanics_20261208_r1/attempt003/worlds.jsonl \
  --predictions /tmp/controlled-property-o-mechanics/predictions.jsonl \
  --timing-records /tmp/controlled-property-o-mechanics/timing_records.jsonl \
  --report /tmp/controlled-property-o-mechanics/timing_replay.json
