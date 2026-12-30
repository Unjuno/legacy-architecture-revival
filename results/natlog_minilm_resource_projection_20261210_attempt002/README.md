# MiniLM target-context resource projection — attempt 002

**Status: `PASS_RESOURCE_PROJECTION_ONLY`; benchmark payload `NOT_ACCESSED`; H1/H2/H3 `NOT_RUN`.** The run was preregistered in [Amendment 001](../../research/NATLOG_WHIC_RESOURCE_PROJECTION_AMENDMENT_001_20261210.md) and executed with the frozen runner after commits `8d20ffc` and `3e7a5c0`. The original synthetic attempt001 remains preserved; this attempt raises the iteration cap and scales the rows to an approximate train+dev workload.

## Measurements

On CPU (AMD EPYC 9V74; five visible CPUs, five PyTorch threads), Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, scikit-learn 1.8.0 and NumPy 2.3.5:

- 16,000 synthetic pairs / 32,000 target contexts, FP32 MiniLM batch 32, max length 128.
- Pinned `all-MiniLM-L6-v2` revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; weight SHA-256 matched `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db`.
- Model load 0.569 s; feature extraction 137.56 s, 232.62 contexts/s; float32 feature cache 49,152,000 bytes, SHA-256 `e9331bb8fbadc5017c3b48993ac12e27262e34fbbb2301a8a67e386a6420967d`.
- Five balanced random-label logistic heads (`lbfgs`, `C=1`, `tol=1e-4`, `max_iter=2,000`) took 35.61 s total. All converged at 272–334 iterations; per-seed timing and iterations are in [raw_output.json](raw_output.json).
- Total profile wall time 173.93 s; process peak RSS 626,584 KiB.

For the proposed split fractions, this approximates WHiC train+dev feature preparation and fit in under three minutes. A separate test-feature extraction phase would add roughly 49 seconds if throughput matched. These are linear projections from synthetic contexts, not observed dataset costs or accuracy. Previous attempt001 at 200 iterations hit the cap; the 2,000-iteration setting avoids that cap on this synthetic fixture.

## Limits and decision

This closes only the CPU budget concern for the MiniLM feature/head slice. It does not establish convergence on WHiC labels, static WordNet coverage, sparse-head timing at scale, exact sequence-length distribution, overlap filtering, FraCaS applicable-item coverage, full route memory with all assets, or any H1 result. The H1 draft remains `DRAFT_ONLY`; this profile alone does not authorize payload use. The next gate is the data-free A/B/C provider integration and scope/fallback audit.

Reproduce with:

```sh
python experiments/natlog_h1/run_minilm_resource_projection_attempt002.py
```
