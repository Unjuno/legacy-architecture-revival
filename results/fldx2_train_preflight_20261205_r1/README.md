# R59 FLDx2 train-only structure preflight

**Decision: `PREFLIGHT_FAIL` under the frozen candidate-size gate. Independent audit: `INDEPENDENT_AUDIT_PASS`.** The failure is candidate feasibility only. It does not reject the FLDx2 corpus, first-order reasoning, marker passing, or the overall research goal. No model or prediction was produced; official validation and test were not fetched or opened.

## H/T/D/C/U

- **H:** The pinned official train split contains enough internally consistent records in one bounded propositional fragment to justify a later classical proof-engine comparison.
- **T:** Stream all 100,000 rows from the official train shard at Hub revision `4ed4bc0dac57ebe4b34020070f29f8105d672e57`. Exclude all rows matching the two R58 search-preview `(hypothesis, hypothesis_formula)` pairs from every aggregate. Count core-field nulls, delimiter balance, fact-ID alignment, proof-list lengths, labels, formula operators, quantifiers, atom/depth/step bins, duplicate fingerprints, and records within the frozen bounded propositional fragment. No raw records are retained.
- **D:** The preflight passes only with at least 10,000 bounded propositional rows and ≥1,000 examples per `world_assump_label`. **FAIL:** 5,776 rows meet the fragment definition. Per-label support within it is `PROVED=1,822`, `DISPROVED=1,804`, `UNKNOWN=2,150`; all per-label floors pass, but the total-count floor does not.
- **C:** The fragment was deliberately propositional, nonquantified, limited to eight atoms, five facts and twenty operators. Its scarcity says nothing about broader first-order logic; 82,140 formula strings across the inspected fields contain quantifier syntax.
- **U:** No hypothesis is tested about natural-language extraction, model quality, full proof search, H1/H2/H3, efficiency, held-out generalization or historical causes.

## Observed integrity and corpus profile

- Downloaded bytes: **146,752,870**; SHA-256: `fd6c71ab50e05c0cc633cb8d7df3b03b9697d3e5afd0651b5460332e7fd2d429`, matching the pinned Hub LFS metadata.
- All **100,000** rows were read once; **2** preview-matching records were excluded, leaving **99,998** analysis rows.
- All seven core fields were non-null on every analysis row. `facts` and `facts_formula` are empty together in 23 rows; this is reported but not counted as a null.
- Formula/proof delimiter integrity: **362,761/362,761** checks valid.
- Fact-ID alignment with the declared translation-distractor count: **99,998/99,998**.
- Positive proof and formal proof list lengths match on **99,998/99,998** rows (20,764 empty/empty, 79,234 one/one).
- Input fingerprint duplicates: **1**.
- Label counts after the two exclusions: `PROVED=33,610`, `DISPROVED=33,424`, `UNKNOWN=32,964`.
- The pinned shard has proof depths 0–3 on answerable cases; `UNKNOWN` rows carry null proof depth. Formula strings span first-order quantification and many other connectives, outside the R59 scope.

The frozen gate and its exact scope are in [R59](../../../research/R59_FLDX2_TRAIN_PREFLIGHT_PLAN.md). R58 source and license provenance are in [the candidate audit](../../../research/R58_FLDX2_CANDIDATE_AUDIT.md). The next train-only scope audit is registered in [R60](../../../research/R60_FLDX2_HORN_SCOPE_PLAN.md); it will evaluate a distinct, wider safe universal-Horn fragment and will not reuse R59's propositional gate as if it had passed.

## Reproduction

The train shard is 146.8 MB and is not committed to Git; its author-controlled pinned source and SHA-256 are given above. Re-download only that shard and follow [the R59 runner instructions](../../../experiments/r59_fldx2/README.md). The environment was Python 3.12.14, pyarrow 18.1.0, Linux x86_64, 5 CPU cores, 18.4 GB host-visible memory, and 15.4 GB free disk at run start. No GPU or paid service was used.

```bash
sha256sum -c results/fldx2_train_preflight_20261205_r1/SHA256SUMS
/tmp/r59_fldx2_env/bin/python scripts/verify_fldx2_train_profile.py \
  --input /tmp/fldx2_train.parquet \
  --profile results/fldx2_train_preflight_20261205_r1/attempt_001/profile.json \
  --output /tmp/r59-verify.json
```

The independent verifier recomputes the aggregates without importing the profiler and reports `INDEPENDENT_AUDIT_PASS` with zero mismatches. The public train shard itself remains outside the result archive; the aggregate profile, audit output, and their checksums are retained in `attempt_001/`.

## Exposure controls and limits

The two rows shown during the R58 search preview had unknown split attribution; all records matching their normalized hypothesis/formula pairs were skipped in R59 and in the independent verifier. R59 reads no validation or test file and contains no copied corpus text. This is an exploratory train-only structural feasibility result, not a benchmark score or a causal explanation for any historical architecture.
