# Silkie defeater opponent-index mutation — attempt 001

Status: **`PASS_PATCHED_DIAGNOSTIC`; ONE-LINE TEMPORARY VARIANT MATCHES THE AUTHORED SUITE.** This is an exploratory source diagnosis, not an upstream fix, exact formal conformance proof, or benchmark result.

## H / T / D / C / U

- **H:** The F8 discrepancy may be caused by Silkie indexing a defeater as an opponent under its own head instead of under the opposite literal whose conclusion it is intended to prevent.
- **T:** At pinned Silkie commit `d74187b5807e9f7a284e7540cff393e7c12e81f9`, verify the original source hash, make an isolated temporary copy, change only `opponents[r.consequent]` to `opponents[-r.consequent]` in the defeater branch, and rerun F1–F8, the F5/F6 mode controls, and F8's 2×2 option matrix.
- **D:** Diagnostic support if every authored expected label matches after the one-line mutation; this does not establish that the upstream source intended the changed semantics.
- **C:** The fixture or paper interpretation could still be wrong; Silkie implements a related logic; other semantics may differ outside this suite. A behavior change after mutation is not an independent conformance proof.
- **U:** Only the authored finite-ground cases are evaluated. No formal-methods review, general proof, benchmark data, or performance test was performed.

## Source trace and result

Maher et al. (2020), §2 states that defeaters “cannot be used to draw any conclusions; their only use is to prevent some conclusions.” In §4's `+∂_{||}` condition, all opposing rules `s ∈ R[~q]` must either be inapplicable or defeated by an applicable superior rule concluding `q`. For a defeater headed `¬q`, it should therefore be looked up as an opponent to `q`.

At the pinned Silkie source, the opponent table for ordinary rules stores a rule under the complement of its head (`opponents[-r.consequent]`), while the defeater branch stores it under its own head (`opponents[r.consequent]`, source lines 184–190). The ordinary-rule inference path queries `opponents[rk.consequent]`. On F8, this leaves the `¬q` defeater out of the `q` rule's opposing-rule list. The index-direction diagnosis is therefore directly consistent with the source path and observed output.

The temporary one-line mutation changed F8 from PROVED/DISPROVED to UNKNOWN/UNKNOWN in all four settings. It also passed all **11/11** authored fixture/sensitivity rows. This supports the index-direction explanation for the observed discrepancy, while leaving exact upstream intent and broader conformance unresolved.

## Provenance and reproduction

- Upstream repo: [`mpomarlan/silkie`](https://github.com/mpomarlan/silkie), commit `d74187b5807e9f7a284e7540cff393e7c12e81f9`.
- Upstream `silkie.py` SHA-256: `3aef6e8520bf31860d051ef52827a6b2c0780128ed2a7a9f3dbfa083e4a0db34`.
- Temporary patched source SHA-256: `b4a58bd8bcbbd84484c5192668c85229555fd7d3f57b5ce37225c2f71af1964a`.
- Python 3.12.14; optional `igraph` absent; no package installation. The script verifies the upstream commit and source hash, applies the change only in a temporary package copy, and preserves full outputs.

```bash
python scripts/diagnose_silkie_defeater_operator_index.py \
  --silkie-path /tmp/legacy_revival_silkie \
  --output /tmp/silkie_f8_index_mutation.json
```

Raw output: [observed.json](observed.json); checksum: [SHA256SUMS](SHA256SUMS). The prior unchanged-upstream discrepancy is [attempt004](../boardgameqa_silkie_fixture_crosscheck_20261209_attempt004/README.md). No dataset payload was accessed.
