# Route O exact-oracle mechanics run

Status: `PASS_MECHANICS_ONLY`; no registered H1 decision.

Route O consumes the generated world annotations directly as an exact-oracle diagnostic, builds the canonical two-edge graph, and invokes the same marker executor used by A/B/E. This is an upper bound whose perfect score is expected by construction. It does not measure language acquisition or a deployable path.

## Attempt 001

Input: the 100-world, seed-11, 16-entity synthetic development mechanics group already archived under [H2 attempt003](../controlled_property_h2_runner_mechanics_20261208_r1/attempt003/worlds.jsonl). O emitted 1,600 answers, 2,400 raw triples, and 100 timing groups. Independent replay reports 1,600/1,600 correct answers, 2,400/2,400 exact triples across all 100 graphs, and valid component sums for all 100 timing groups. Confirmation guard probe rejected before opening a deliberately nonexistent input because no development manifest/authorization was supplied.

## Reproduction

```bash
python scripts/run_controlled_property_o.py \
  --worlds results/controlled_property_h2_runner_mechanics_20261208_r1/attempt003/worlds.jsonl \
  --output-dir /tmp/controlled-property-o-mechanics \
  --mode mechanics-only
```

Then run `verify_controlled_property_predictions.py` with `--expected-routes O`, `verify_controlled_property_extractions.py` with `--expected-routes O`, and `verify_controlled_property_timings.py` on the corresponding files. Full commands and hashes are archived in `attempt001/`.

Amendment 015 excludes route F from confirmation-grade manifests pending a separate executable specification. Route O remains diagnostic-only. No registered data, confirmation data, or external model was used.
