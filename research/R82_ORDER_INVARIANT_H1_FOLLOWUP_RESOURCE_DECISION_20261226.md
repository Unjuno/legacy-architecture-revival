# R82 fresh H1 follow-up resource decision

Date: 2026-12-26. Status: **`NOT_RUN_RESOURCE_LIMIT`; no task data generated.** This records the pre-data resource gate in the registered [H1 follow-up](R82_ORDER_INVARIANT_H1_FOLLOWUP_PREREGISTRATION_20261226.md). No preregistered cap or quality criterion was changed.

## H / T / D / C / U

- **H:** The frozen three-seed A/B follow-up is executable only if its conservative full-run CPU estimate including the registered 15% margin is at most 32,000 process CPU-seconds.
- **T:** From clean source commit `87493649d5fb3498a65463b1d1599fee4b51cd04`, load the exact registered public FLAN-T5-small revision and verify its safetensors hash. Profile eight CPU training steps at batch four using a 192-token source and 36-token target, then eight single-request tokenizer+greedy-generation paths. Project 3,105 fit steps per route, 1,024 dev QEs per route, and six paired route/seed runs. No task data are needed or used.
- **D:** Measured train-step mean: 2.438 CPU seconds; mean full-path query: 0.514 CPU seconds; model parameter storage: 307,844,608 bytes; process peak RSS: 2,417,816 KiB. Unmargined total projection: 49,296.1 CPU-s; with the frozen 1.15 multiplier: 56,690.5 CPU-s. Because both exceed 32,000, classify the H1 follow-up `NOT_RUN_RESOURCE_LIMIT` and stop before data generation.
- **C:** The estimate extrapolates eight steps and eight short generic requests; train step lengths and greedy outputs may differ on actual generated examples. No task accuracy was observed. The run cap protects the registered budget; the profile is not a full-run measurement.
- **U:** This is a one-host CPU projection. It says nothing about H1 accuracy, attention-free serving, H2/H3, or architectural superiority. Peak RSS is for one local model process and is not an inference-path limit for a finished experiment.

## Execution and environment

- CPU: Intel Xeon Platinum 8573C; five logical CPUs visible; two training threads and one serving thread.
- Runtime: Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, Tokenizers 0.20.3, SentencePiece 0.2.0, ProbLog 2.3.0, Safetensors 0.4.5, NumPy 2.3.5.
- The public pinned model snapshot was downloaded to `/tmp` and its weight SHA-256 matched `495fa51e204676f1a857a9fc13c4c89f3f5ba9f480b898cebca02add25e6d749`. The model is not copied into the repository.
- No fit/development/confirmation rows, labels, predictions, or old R82 output were created, opened, repaired, or scored. No paid API or external compute was used.
- Exact profile source/output and archive hashes are in [attempt001](../results/r82_order_invariant_h1_resource_preflight_20261226_attempt001/README.md).

## Next-step boundary

The registered H1 follow-up is not executable under its frozen cap and remains `NOT_RUN_RESOURCE_LIMIT`. A materially different lower-compute study would need its own preregistration and resource projection before new data; this result does not authorize changing the failed plan in place. Overall research objective remains **ACTIVE / NOT COMPLETE**.
