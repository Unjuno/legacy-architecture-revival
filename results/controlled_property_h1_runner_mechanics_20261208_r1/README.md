# H1 A/B runner mechanics fixture

Status: `PASS_MECHANICS_ONLY`; H1 outcome: `NOT_RUN`.

This archive preserves the final synthetic fixture, raw inputs, predictions, extractions, timings, trained temporary BIO head, runner report, the three independent replay reports, SHA256SUMS, and a negative confirmation-ordering probe. It also preserves two earlier smoke attempts under `failed_attempts/`; they are kept to document the regex/parser and prediction serialization defects caught before registered use.

## Final fixture

One generated seed-11 train world and one generated seed-11 development world, both at 16 entities. The final run produced 32 answers (A/B × 16 queries), 48 raw fact extraction records (A/B × 24 facts), and 2 timing records. The frozen MiniLM files matched the pinned weight SHA-256, tokenizer Git-blob SHA-1, and config Git-blob SHA-1 documented by the runner.

- Prediction integrity replay: `PASS`, 32 rows. Both routes were incorrect on all 16 questions; empty answers are counted as wrong, not malformed.
- Raw extraction integrity replay: `PASS`; A and B each produced 0/24 gold triples and 24 empty outputs.
- Timing integrity replay: `PASS`, 2 records, exact component sums.
- Quality interpretation: exploratory only. A is a train-template parser evaluated on deliberately held-out development templates; B was fitted from one small world. No H1 hypothesis decision, generalization claim, or speed comparison follows.

## Reproduction

From the repository root, with the pinned public MiniLM revision already cached or network access available:

```bash
python scripts/run_controlled_property_h1.py \
  --fit-worlds results/controlled_property_h1_runner_mechanics_20261208_r1/fit.jsonl \
  --worlds results/controlled_property_h1_runner_mechanics_20261208_r1/dev.jsonl \
  --output-dir /tmp/legacy-ar-h1-reproduction \
  --mode mechanics-only --partition development
python scripts/verify_controlled_property_predictions.py \
  --worlds results/controlled_property_h1_runner_mechanics_20261208_r1/dev.jsonl \
  --predictions /tmp/legacy-ar-h1-reproduction/predictions.jsonl \
  --expected-routes A,B --report /tmp/legacy-ar-h1-reproduction/prediction_replay.json
python scripts/verify_controlled_property_extractions.py \
  --worlds results/controlled_property_h1_runner_mechanics_20261208_r1/dev.jsonl \
  --extractions /tmp/legacy-ar-h1-reproduction/extractions.jsonl \
  --report /tmp/legacy-ar-h1-reproduction/extraction_replay.json \
  --expected-routes A,B
python scripts/verify_controlled_property_timings.py \
  --worlds results/controlled_property_h1_runner_mechanics_20261208_r1/dev.jsonl \
  --predictions /tmp/legacy-ar-h1-reproduction/predictions.jsonl \
  --timing-records /tmp/legacy-ar-h1-reproduction/timing_records.jsonl \
  --report /tmp/legacy-ar-h1-reproduction/timing_replay.json
```

Environment observed: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64, one CPU thread, float32 execution. No GPU, paid API, or external compute was used.

Next: integrate A/B with full schema-v2 run accounting, fit/artifact binding, five-seed inventory, statistical aggregation and gate finalization; run a complete temporary bundle and resource profile before generating registered data. See [Amendment 018](../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_018.md) and [Audit 013](../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_013.md).
