# R55 QUITE negative-answer evidence replay: full network

**Result: all ten negative answers coincide with inconsistent evidence under the complete pinned ProbLog subnetworks.** This corrects R54's invalid model construction.

The runner read only the 13 R51-allowlisted official-train JSON files. It then read full numeric-premise and QE ProbLog files for the five train subnetworks containing negative answers (5 each). It reconstructed each BN by concatenating all premise blocks, matching the official reader, and appended the correspondingly indexed QE block. ProbLog 2.3.0 returned `InconsistentEvidenceError` for all 10 negative-answer queries: 8 fit and 2 feasibility-validation. No case returned a valid posterior, a generic solver error, or an unaligned query result. No exact negative value, text, ID, filename, program, or solver message is stored.

This strongly supports that the single repeated negative value acts as a sentinel for zero-probability/inconsistent evidence in these observed cases. The paper describes the field as a numeric probability (§3.3.2) and the repository does not document this sentinel, so intended semantics remain an inference from the deterministic program replay, not an explicit corpus contract. R51's original feasibility decision remains **FAIL** under its frozen `[0,1]` requirement. A later protocol may explicitly model a verified `undefined-posterior` class, with rationale recorded before predictive evaluation; it must not silently relabel the R51 result.

| Partition | Negative answers | Inconsistent evidence | Valid posterior | Other outcomes |
|---|---:|---:|---:|---:|
| Fit | 8 | 8 | 0 | 0 |
| Feasibility validation | 2 | 2 | 0 | 0 |
| **Total** | **10** | **10** | **0** | **0** |

R54 is separately archived as an invalid execution caused by omitting premise blocks. R55 is the valid corrected replay. Neither run is a model accuracy, speed, H1/H2/H3, or deployment result. Official validation/test and custom-test groups remain unopened.

Sources: Schrader et al. (2024), [QUITE](https://aclanthology.org/2024.emnlp-main.153/) §3.3.2; pinned [official dataset reader](https://github.com/boschresearch/quite-emnlp24/blob/2d5197b867452da937ab9cd44091ec962da8a0b4/data/quite.py). ProbLog Python API: [official docs](https://problog.readthedocs.io/en/latest/python.html); version 2.3.0. Payload and software digests are in `profile.json`.

Protocol: [`R55`](../../research/R55_QUITE_NEGATIVE_EVIDENCE_REPLAY_FULL_NETWORK.md). Runner: [`audit_quite_negative_evidence_replay_full_network.py`](../../scripts/audit_quite_negative_evidence_replay_full_network.py).

Reproduce:

```bash
PYTHONPATH=/path/to/problog-2.3.0 python scripts/audit_quite_negative_evidence_replay_full_network.py --output results/quite_negative_evidence_replay_full_network_20261205_r1/profile.json
(cd results/quite_negative_evidence_replay_full_network_20261205_r1 && sha256sum -c SHA256SUMS)
```
