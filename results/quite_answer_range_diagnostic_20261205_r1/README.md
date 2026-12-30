# R52 QUITE train-only answer-range diagnostic

**Result: percentage-scale pattern UNSUPPORTED.** R52 read only official-train JSON for the 13 R51-allowlisted subnetworks; it made 13 JSON payload requests. No official validation/test, ProbLog, or unapproved group payload was requested. Exact answer values and example IDs/text were not retained.

| Partition | Answers | `x < 0` | `0 < x < 1` | `x = 0` | `x = 1` | `x > 1` | nonnumeric/nonfinite |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fit | 215 | 8 | 182 | 16 | 9 | 0 | 0 |
| Feasibility validation | 23 | 2 | 9 | 8 | 4 | 0 | 0 |
| **Total** | **238** | **10** | **191** | **24** | **13** | **0** | **0** |

All ten R51 out-of-range values are negative; none exceed 1. This rules out a percentage scale as the explanation. The paper says QE ground truth is a numeric probability computed from the underlying probabilistic model (§3.3.2), and the official repository README calls `answer` the numeric probability. Neither source documents negative answers as a sentinel. Therefore the observed negatives are outside the documented probability range; whether they are an undocumented sentinel or erroneous labels is unresolved. R51 remains **FAIL**, without threshold changes.

This diagnostic did not check answer-vs-ProbLog correctness, train another model, predict, measure efficiency, or establish H1/H2/H3. The validation query-count shortage remains. The next preregistered step will test whether the ten negatives share a single exact value without storing that value, a limited sentinel-pattern diagnostic.

Primary sources: [Schrader et al. (2024), QUITE, ACL Anthology](https://aclanthology.org/2024.emnlp-main.153/) (§3.3.2); [pinned official repository README](https://github.com/boschresearch/quite-emnlp24/blob/2d5197b867452da937ab9cd44091ec962da8a0b4/README.md) (Data Fields). Dataset source is pinned at `2d5197b867452da937ab9cd44091ec962da8a0b4`; metadata Git blob SHA-1 and JSON aggregate SHA-256 values appear in `profile.json`.

Protocol: [`R52`](../../research/R52_QUITE_ANSWER_RANGE_DIAGNOSTIC.md). Runner: [`audit_quite_answer_range_bins.py`](../../scripts/audit_quite_answer_range_bins.py).

Reproduce:

```bash
python scripts/audit_quite_answer_range_bins.py --output results/quite_answer_range_diagnostic_20261205_r1/profile.json
(cd results/quite_answer_range_diagnostic_20261205_r1 && sha256sum -c SHA256SUMS)
```
