# NatLog stochastic-head synthetic resource gate attempt001

Date: 2026-12-10. Status: **PASS_SEEDED_SYNTHETIC_RESOURCE_GATE**.

## H / T / D / C / U

- **H:** The corrected stochastic B/C logistic heads can train with distinct random seeds and converge within the registered 3,600-second phase cap at 16,000 synthetic pairs.
- **T:** Generate 16,000 deterministic synthetic ordered context pairs (32,000 contexts), extract pinned MiniLM target-span vectors, make sparse target-marked TF-IDF pair features, and fit five SAGA logistic heads per route at seeds 7301–7305. Balanced random labels are independent of feature-generating lexical relations. CPU only, five threads, FP32; no benchmark or WordNet examples.
- **D:** Pass requires all ten heads to converge below 2,000 iterations and within 3,600 seconds, finite coefficients, at least two distinct coefficient hashes per route, verified frozen weight hash and complete raw configuration.
- **C:** Synthetic context lengths/content and random labels do not predict convergence on WHiC labels. Random optimizer order is one uncertainty source, not independent data resampling. No full parser/WordNet/fallback/answer path is included.
- **U:** No benchmark accuracy, leakage audit, real-data coverage, calibration, H1/H2/H3, H2 serving efficiency or historical-cause evidence.

## Results

- Total CPU run was local CPU, FP32, five threads; pinned MiniLM `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, `model.safetensors` SHA-256 `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db`.
- All 32,000 target contexts encoded; the 16,000×768 float32 cache is 49,152,000 bytes. Cache SHA-256 and all exact settings are in `raw_output.json`.
- Five B fits converged in 528–544 iterations, 44.39–46.70 s each.
- Five C sparse fits converged in 82–189 iterations, 0.85–2.04 s each.
- End-to-end resource route: 374.49 s wall; process peak RSS 565,776 KiB.
- All ten coefficient hashes are distinct within each route. Exact seed-level records are in the raw output.

This closes the synthetic resource gate only. It does not validate convergence on WHiC supervision or establish that SAGA seed variation produces meaningful generalization uncertainty.

## Reproduction

```bash
python -m py_compile experiments/natlog_h1/run_seeded_whic_synthetic_resource_gate.py
python -m experiments.natlog_h1.run_seeded_whic_synthetic_resource_gate
```

Overall research objective remains **ACTIVE / NOT COMPLETE**.
