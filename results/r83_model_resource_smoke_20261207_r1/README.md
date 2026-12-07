# R83 local encoder resource smoke r1

Date: 2026-12-07. **`SMOKE_PASS`; no quality score, no benchmark.** This checks that the proposed encoder can be loaded and run locally without a hosted inference service.

## Model and integrity

Model: `BAAI/bge-small-en-v1.5`, revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`. The existing pinned-asset verifier checked all 11 archived model files; `model.safetensors` SHA-256 is `3c9f31665447c8911517620762200d2245a2518d6e7208acc78cd9db317e21ad` (133,466,304 bytes). Files reside outside the repository under `/tmp/r83_bge_small_en_v1_5`; they are not committed. No paid API or hosted inference was used.

## Reproduction and observed resource probe

```bash
python experiments/faustus_r87_view_application/download_model.py --model-dir /tmp/r83_bge_small_en_v1_5
python scripts/r83_model_resource_smoke.py --model-dir /tmp/r83_bge_small_en_v1_5 > results/r83_model_resource_smoke_20261207_r1/run.json
```

Smoke runner SHA-256: `fe6e3e20257d1d717202e0fcfec30367e768a05de9e27aa7ef314408950f3ea4`. Captured `run.json` SHA-256: `69f03e4630b84c6f3ed02b1fcf0f5078e5f8c42948338bc8a8295d6f91d33af2`.

The archived [`run.json`](run.json) contains four hand-authored short strings, hidden-state shape `[4, 10, 384]`, first load time about 0.96 s, first forward about 0.054 s, and process peak RSS 408,396 KiB. This was one process on a virtualized x86_64 KVM worker reporting AMD EPYC 9V74 80-Core Processor, with 5 visible CPUs, CPU-only PyTorch 2.6.0, Transformers 4.46.3, and two Torch threads. These startup/first-forward numbers are environment-specific smoke measurements, not a stable latency benchmark and not an end-to-end serving-path comparison.

## H / T / D / C / U

- **H:** the pinned BGE encoder can be loaded and used locally on a CPU-only worker within the available memory envelope.
- **T:** verify all pinned model file hashes, then run the resource-smoke script on four fixed, authored cue strings without labels or scoring.
- **D:** `PASS_RESOURCE_SMOKE_ONLY`; local load and forward succeeded. This does not show that BGE understands the task, that the planned readout is trainable/adequate, or that any architecture is efficient.
- **C:** one short batch and one process do not characterize sustained throughput, memory under full serving, worker contention, or training cost. Texts are design fixtures, not natural benchmark data.
- **U:** no model quality, H1/H2/H3 result, data generation, energy, or speed comparison was measured.

Overall objective remains ACTIVE. The R83 protocol is still pre-data and unregistered.
