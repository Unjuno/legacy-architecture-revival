# R0 HDC digits exact reproduction

Status: **REPRODUCED** for the fixed clean split and per-seed method metrics. This is an exact reproduction of the historical, already-inspected sklearn digits pilot, not a new split, confirmation, or fresh evidence for broad HDC effectiveness.

## Design and provenance

The original runner and protocol were left unchanged. It uses bundled `sklearn.datasets.load_digits`, 1,347 training and 450 test examples from a stratified split (`random_state=2026`), and seeds 11, 22, 33. It evaluates A–G: raw HDC, teacher features + HDC, distilled MLP features + HDC, attention teacher, directly trained MLP features + HDC, plain MLP, and distilled MLP. The archived runner SHA-256 is `24bc8159217db8d497b4de483f58275b0584d00c3dd22d9b244c503a3a8d1315`.

The reproduction ran on CPU-only Linux, AMD EPYC 9V74 with 5 exposed CPUs, one thread, Python 3.12.14, PyTorch 2.10.0+cpu, NumPy 2.3.5, scikit-learn 1.8.0, SciPy 1.17.0, and threadpoolctl 3.6.0. The historical run used Python 3.13.5 with the same listed model/library versions. CPU clocks were not pinned. No dataset payload was downloaded or stored.

`run_01/` preserves the first failed launcher attempt. `/usr/bin/time` is not installed in this container, so that attempt stopped before the Python experiment started and scored zero examples. `run_02/` is the actual reproduction; a pre-run protocol amendment records the standard-library subprocess timing and peak-RSS measurement replacement.

## Findings

The archived verifier and the new independent reproduction verifier both pass. Labels, test indices, all 21 method/seed metric rows, and every one of the **9,450 clean predictions** match the historical archive exactly. Accuracy, noisy/shifted aggregate accuracy, teacher agreement, and persistent model-byte counts also match exactly.

| Method | Clean accuracy | Median batch-1 latency | Stored model bytes |
|---|---:|---:|---:|
| Raw binary HDC | 85.26% | 11.58 µs | 132,480 |
| Teacher + HDC | 96.44% | 275.12 µs | 255,680 |
| Distilled MLP + HDC | 96.07% | 16.31 µs | 121,472 |
| Attention teacher | 96.67% | 222.80 µs | 158,056 |
| Plain MLP + HDC | 92.96% | 16.29 µs | 121,472 |
| Plain MLP | 96.37% | 7.44 µs | 23,848 |
| Distilled MLP | 97.78% | 7.19 µs | 23,848 |

The exact clean results reproduce; current latency medians differ from the first run, so those cross-run values remain descriptive. The three NumPy MLP baselines and HDC heads share the same CPU backend. On this task, plain and distilled MLPs are both more accurate than the HDC variants except teacher + HDC's 96.44% versus plain MLP's 96.37%, and are substantially smaller and faster than the HDC systems. The 0.07 pp teacher-HDC/plain-MLP difference is descriptive with only this fixed split and three fitted seeds, not proof of a meaningful advantage. No HDC efficiency advantage is established.

Reproduction wall time (including training and all runner benchmarks) was 42.616 s; child-process peak RSS was 430,324 KiB. Model bytes are the runner's persistent parameter/array count and do not include runtime allocations. These measurements are machine- and clock-dependent. Energy was not measured.

## Reproduction and verification

Install the runner requirements and the official CPU PyTorch 2.10.0 wheel, then run from the repository root to a fresh directory:

```bash
python experiments/hdc_digits/hdc_revival.py \
  --out results/hdc_digits_reproduction_YYYYMMDD/run_01 \
  --seeds 11 22 33
python scripts/verify_hdc.py results/hdc_digits_reproduction_YYYYMMDD/run_01
```

To verify this specific exact-reproduction archive against the original historical archive:

```bash
python scripts/verify_hdc_reproduction.py \
  --historical results/hdc_digits_pilot \
  --run results/hdc_digits_reproduction_20261204/run_02
(cd results/hdc_digits_reproduction_20261204/run_02 && sha256sum -c SHA256SUMS)
(cd results/hdc_digits_reproduction_20261204/run_01 && sha256sum -c SHA256SUMS)
```

The result archive includes both run records, predictions, per-seed metrics, command output, environment/measurement manifest, and checksums. The run-02 JSON does not save perturbed-input predictions, so its noisy and shifted aggregates cannot be independently recalculated from archived per-example outputs. `R0_HDC_REPRODUCTION_PLAN_20261204.md` preserves the protocol and pre-run amendments; the historical pilot and its limits remain documented in [the original result](../hdc_digits_pilot/README.md).
