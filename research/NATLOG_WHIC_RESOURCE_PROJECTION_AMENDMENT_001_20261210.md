# Amendment 001 — WHiC-scale synthetic resource projection

Date: 2026-12-10. Status before run: **PREREGISTERED DATA-FREE RESOURCE MEASUREMENT; NO WHiC/FraCaS ROWS OR LABELS ACCESSED.**

## H / T / D / C / U

- **H:** The proposed five-seed MiniLM target-context feature plus logistic-head training can be executed within the project's per-phase 60-minute CPU budget at a synthetic scale approximating WHiC train+dev. This is only a resource feasibility hypothesis.
- **T:** Generate 16,000 synthetic ordered context pairs with unique word targets and lengths matching the earlier synthetic fixture family; verify the pinned MiniLM weight hash; encode 32,000 target contexts using batch 32 and max length 128; fit five independent binary logistic heads (`lbfgs`, `C=1`, `tol=1e-4`, `max_iter=2,000`) on deterministic balanced random labels. Record feature extraction, fit time and iterations per seed, cache bytes, model load, total wall time, CPU/RSS, versions and all synthetic generation seeds. Do not evaluate accuracy or inspect data-source payloads.
- **D:** `PASS_RESOURCE_PROJECTION_ONLY` if all five finite heads complete, total route stays below 60 minutes, and exact model/code/output hashes are captured. Nonconvergence at the iteration cap is recorded and prevents calling it a converged fit, but does not erase the measured upper-bound cost. Any run interruption or budget overrun is preserved and labeled.
- **C:** Synthetic contexts and random labels do not model WHiC token lengths, class signal, sparse C head, parser, WordNet fallback, or real train/dev leak filtering. The profile can under- or over-estimate actual training time and cannot establish H1 or candidate utility.
- **U:** Actual split row counts, unique-context proportion, sequence lengths, class balance, convergence on real labels, parser/WordNet route, complete result scoring, memory under joint asset loading, and total end-to-end study cost remain unknown.

## Fixed projected workload and limits

The source screen reports 22,781 total pairs with a 70/5/25 split; 16,000 pairs approximate the combined 75% train+development fraction (rounded upward). The profile uses the already pinned `all-MiniLM-L6-v2` snapshot at `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, weight SHA-256 `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db`, local CPU inference, five intra-op threads, FP32, batch 32 and max token length 128. No dimension, optimizer, solver or iteration setting will be selected from WHiC outcomes because none are accessed.

This projection is separate from the future benchmark protocol and cannot authorize dataset access by itself. No quality metric, speed advantage or H1/H2/H3 outcome is produced.
