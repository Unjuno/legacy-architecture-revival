# R107 candidate-distribution reporter mechanics — attempt 001

**Status:** `PASS_MECHANICS_ONLY` on an isolated hand-authored fixture. The fixture uses `fit/0/0`, outside prototype seed namespaces; confirmation is explicitly rejected. These fixture bits are not registered data or semantic truth.

## H / T / D / C / U

- **H:** The reporter can enumerate all 1,056 query tuples, compare full and witness-only candidate masks, and enforce the fit/dev-only gate.
- **T:** Run against the isolated one-record fixture with the explicit fixture option; separately rename its split/identity to confirmation and require rejection.
- **D:** 1,056 queries were evaluated. Witness-only output had the six planted proposal bits; the fixture's full noise-shaped input had 21 total candidate bits, including 15 additional bits by simple full-minus-witness-only subtraction. Confirmation was rejected. These counts are mechanics outputs from one isolated fixture only and are not usable as R107 prevalence estimates.
- **C:** Extra bits may reflect the artificial fixture/noise stream and the source-derived matcher. The difference does not classify any candidate as semantically accepted; it also misses additional noisy derivations of already-positive bits.
- **U:** One graph, one arbitrary isolated seed, no model or cluster uncertainty, and no external semantic gold. No production split exists; H3 remains NOT_RUN.

Reproduce with:

```bash
python scripts/check_r107_label_distribution_mechanics.py
```

The result source snapshots are hash-bound. The prior uncommitted `107xxx` fixture output is not retained as evidence; this isolated fixture supersedes it.
