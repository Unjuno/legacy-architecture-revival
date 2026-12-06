# R51 QUITE train-only group feasibility

**Status: FAIL for the preregistered split. This is a data-feasibility screen, not H1/H2/H3 evidence.**

The pinned QUITE release metadata was read and only official-`train` JSON, numeric-premise ProbLog, and evidence/query ProbLog payloads from the frozen fit/validation source groups were requested (13 subnetworks; 39 payload requests). No official validation/test payload was requested. The future custom-test groups DIABETES and HEPAR2 were not requested. No individual text, ID, answer, or ProbLog content is retained.

| Partition | Numeric premises | QE questions | Premise/QE block alignment | Out-of-range numeric answers | Result |
|---|---:|---:|---:|---:|---|
| Fit (6 source networks) | 555 | 215 | 11/11 subnetworks for both | 8 | Count gates pass; answer-range gate fails |
| Feasibility validation (2 source networks) | 143 | 23 | 2/2 subnetworks for both | 2 | QE gate (25) and answer-range gates fail |

Every retained answer was finite and numeric, but 10/238 exceeded the preregistered [0,1] interval. The released target representation therefore needs diagnosis before these labels can be treated as posterior probabilities. Aggregate hashes, byte counts, per-network-group counts, thresholds, environment and execution details are in `profile.json` and `metadata.json`.

The feasibility criterion is **FAIL**, preserving the original thresholds. The positive point is exact structural count alignment across all 13 subnetworks; this alone says nothing about target semantics or predictive quality. R52's follow-up range screen found the 10 out-of-range values were all negative, with no values above 1. The primary paper (§3.3.2) and official repository's data-field description define `answer` as a numeric probability, so percentages are not an explanation. Whether negatives are an undocumented sentinel or incorrect labels remains unresolved. No models were trained, no predictions or benchmarks were run, and no H1/H2/H3 decision is made.

The first registered execution attempt aborted after the first selected official-train payload because of a runner byte-counter key mismatch. The runner was corrected, then the full allowlisted audit was rerun. The incomplete attempt produced no archived profile.

Protocol: [`R51`](../../research/R51_QUITE_TRAIN_GROUP_FEASIBILITY.md). Runner: [`audit_quite_train_group_feasibility.py`](../../scripts/audit_quite_train_group_feasibility.py). Source: Schrader et al. (2024), QUITE, DOI `10.18653/v1/2024.emnlp-main.153`; pinned repository commit `2d5197b867452da937ab9cd44091ec962da8a0b4`.

Reproduce with:

```bash
python scripts/audit_quite_train_group_feasibility.py --output results/quite_train_group_feasibility_20261205_r1/profile.json
(cd results/quite_train_group_feasibility_20261205_r1 && sha256sum -c SHA256SUMS)
```
