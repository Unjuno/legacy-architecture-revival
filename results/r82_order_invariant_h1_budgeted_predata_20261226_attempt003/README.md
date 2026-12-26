# R82 budgeted H1 pre-data attempt003

**Status: `PASS_RESOURCE_PREFLIGHT`; no task data generated or accessed.** This is the exact clean-tree pre-data profile for the amended implementation at source commit `44618279f103c8da8cd58a354e710b7cef618d83`.

## Frozen inputs and environment

- Hardware: Intel Xeon Platinum 8573C, 5 logical CPUs; training 2 threads, serving 1 thread.
- Python environment packages: torch 2.6.0+cpu, transformers 4.46.3, tokenizers 0.20.3, sentencepiece 0.2.0, ProbLog 2.3.0, safetensors 0.4.5, numpy 2.3.5.
- Model snapshot: `google/flan-t5-small@0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`; weight SHA-256 `495fa51e204676f1a857a9fc13c4c89f3f5ba9f480b898cebca02add25e6d749`.
- Worst-case fit size: 1,899 rows; 2 epochs; 950 steps per route; six A/B × seed runs; 1,024 development queries per route.
- Resource cap: 32,000 process CPU-seconds, including the preregistered 15% margin.

## Observed estimate

The data-free profile used 8 training steps and 8 single-request greedy full-path queries. Mean query cost was 0.4680 process CPU-seconds. The extrapolated total was 18,187.0 process CPU-seconds raw and 20,915.0 with the 15% margin, 11,085 seconds below the cap. The model parameter payload was 307,844,608 bytes and process peak RSS was 2,405,344 KiB during profiling. These are preflight measurements, not the study's final end-to-end performance results.

The amended alias/template tokenizer check passed for 32 aliases plus 20 filled template probes, with no unknown tokens and exact round trips. The data-free mechanics check matched three independent parser/compiler paths for 32 order permutations and rejected eight malformed records.

## Reproduction

Run from the repository root at the exact clean source commit with the pinned local model and environment:

```sh
/tmp/legacy-r82-followup-venv/bin/python experiments/r82_budgeted/tokenizer_preflight.py \
  --tokenizer-dir /tmp/legacy-r82-followup-model --output /tmp/r82-tokenizer-preflight.json
/tmp/legacy-r82-followup-venv/bin/python experiments/r82_budgeted/verify_mechanics.py
/tmp/legacy-r82-followup-venv/bin/python experiments/r82_typed_ir/profile_followup_resources.py \
  --model-dir /tmp/legacy-r82-followup-model --epochs 2 --fit-rows 1899
```

The tokenizer and mechanics outputs are preserved here. `profile.json` is the raw profile output; `source_hashes.json` binds the exact code and preregistration/amendment files; `SHA256SUMS` binds this archive. No new fit/development rows, labels, predictions, or confirmation data were created.

## Next gate

This pass authorizes only generation of the separately preregistered fit/development split. The builder must run at its exact registered clean commit. Its output must pass the independent audit (including 1,024 gold ProbLog replays) before any route model is invoked. Model seed 101 is the first paired screen; a B validity result below 95% stops the study. H1 confirmation, H2, H3, natural-language transfer, and efficiency claims remain untested.
