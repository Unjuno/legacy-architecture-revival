# R107 exact density/noise arithmetic

Status: **`PASS_ARITHMETIC_ONLY`; no records, seeds, labels, or model outputs accessed.** Generated 2026-12-08 from the written R107 witness schedule. This is not evidence about observed candidate-label balance, task quality, or runtime.

## H / T / D / C / U

- **H:** The written R107 protocol fixes the total primitive-fact count at 160 sparse or 640 dense while witness paths have a variable but exactly enumerable size. Therefore the two density strata have very different expected noise fractions, which affects how broadly a pooled H3 result may be interpreted.
- **T:** Convolve the 15 independent D* length slots, each uniform on `{0,1,2}`, with the 23 fixed non-D* witness facts. Enumerate all `3^15 = 14,348,907` length assignments by exact integer counting. Subtract witness facts from each fixed density total.
- **D:** The exact count is 23–53 witness facts, mean 38 and variance 10. Sparse graphs therefore contain 107–137 noise facts (mean 122; 76.25% of all facts in expectation); dense graphs contain 587–617 noise facts (mean 602; 94.0625%). The 50/50 graph allocation estimates performance on that specific mixture. It does not support a density-invariant claim. Preserve sparse/dense metrics separately as mandatory descriptive strata and state any result as a balanced-mixture result unless density-specific criteria are preregistered in advance.
- **C:** The candidate classes may respond differently to noise and the GNN may benefit more from higher degree; fixed planted support does not imply equal difficulty. Conversely, this arithmetic alone does not show that either stratum is biased or that pooled performance is misleading.
- **U:** No graph or candidate label was constructed, so actual positive prevalence, noise-enabled collision counts, stratum accuracy, heterogeneity, and power remain unknown. D* values are mechanically defined by the draft; this audit does not establish that the source-derived task is semantically representative.

## Reproduction

From the repository root run:

```bash
python scripts/report_r107_density_noise_arithmetic.py
```

The script writes `arithmetic.json`. Its input is only the fixed arithmetic documented in the R107 draft (15 D* slots, 23 fixed witness facts, 160/640 total facts); it does not import the graph generator or any random stream. The complete exact witness-count histogram and script output are retained in `arithmetic.json`.

## Design consequence

The existing R107 draft's primary estimand is the fixed balanced mixture of 250 sparse and 250 dense graphs per split. A pooled pass can support only that mixture. Future registration must report separate density-stratum quality and cost summaries and must not describe a pooled pass as uniform performance across density. Any stronger claim requires criteria frozen before new registered data are generated.
