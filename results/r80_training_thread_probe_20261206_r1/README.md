# R80 CPU training thread probes

These short mechanics probes are not model evaluations, benchmarks, or evidence for H1/H2/H3. Both use the same pinned FLAN-T5-small revision and three optimizer updates only.

## Correct batch-size-4 probe

`summary.json` records three separate batches of four fit examples, matching the registered R80 training batch size. Measured seconds/update were 1.319 (1 thread), 0.936 (2), and 1.128 (4). This very short probe has high noise and covers only three updates, but it is the correctly shaped pilot. For the next distinct R80 attempt, use two training threads for both A and B, with one thread for latency measurements. Do not combine its results with attempt001's one-thread seed.

Reproduce with:

```sh
python scripts/probe_r80_training_thread_count.py \
  --train-jsonl results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl \
  --model-dir <local-pinned-flan-t5-small-snapshot> \
  --output results/r80_training_thread_probe_20261206_r1/summary.json
```

## Preserved batch-size-12 probe

The earlier `legacy_batch12/` probe is also retained. It constructed one batch of 12 examples and repeated it three times; it was initially described as three minibatches. Its numbers are valid only for that batch shape and must not be used to choose the registered batch-size-4 training configuration. This measurement error and correction are retained explicitly.
