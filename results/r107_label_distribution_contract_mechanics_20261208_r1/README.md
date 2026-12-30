# R107 candidate-bit support arithmetic — attempt 001

**Status:** arithmetic-only, data-free. No graph rows or candidate label bits were generated.

## H / T / D / C / U

- **H:** The fixed five witness pairings provide a calculable minimum support level for the six Table-3 proposal bits and the proposed fit-sampling recipe.
- **T:** Compute the split/query/class counts from the frozen draft arithmetic, without importing the generator or label oracle.
- **D:** Per split: 528,000 query tuples and 3,168,000 class-bit decisions. Guaranteed planted lower bounds are 500 positive bits per class and 2,500 positive tuples; minimum fit rows are 130,500 after adding 128,000 sampled all-negative tuples. Positive weighting is capped at 10 at this lower support. This is not measured label prevalence.
- **C:** Noise may add candidate bits and positive tuples; candidate collisions are suggestions, not accepted semantic inferences. A very high noise-induced prevalence could alter weights and model adequacy.
- **U:** No noise interactions, label manifests, model fit, or dev metrics are observed. No outcome threshold is set by this arithmetic.

Reproduce with:

```bash
python scripts/report_r107_label_distribution_contract.py
```

The runner and JSON are snapshotted and hash-bound in this archive. See [the audit plan](../../research/R107_CANDIDATE_LABEL_DISTRIBUTION_PLAN_20261208.md).
