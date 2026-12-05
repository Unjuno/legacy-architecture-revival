# R63 H1 post-score direction error analysis

This descriptive analysis was run after the frozen H1 score and does not refit models, change criteria, or filter examples. `direction_error_strata.json` contains counts and accuracies from the 4,800 preregistered development clusters and run-006 saved predictions, grouped by relation × held-out fact-template ID × gold entity mention order (16 cells). Every cell has one gold direction by generator design, so strata diagnose systematic held-out template-direction generalization only; they are not independent template samples and support no causal claim. The result confirms correct direction on 8/16 cells for A, 10/16 for each F seed, and 7/16 for each B seed. Run with:

```sh
python scripts/analyze_r63_h1_direction_errors.py \
  --dev results/r63_development_h1_20261205_r1/development.jsonl \
  --predictions results/r63_development_h1_20261205_r1/run_006/predictions.jsonl \
  --output results/r63_development_h1_20261205_r1/analysis/direction_error_strata.json
```
