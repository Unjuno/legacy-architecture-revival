# R53 QUITE negative-answer multiplicity diagnostic

**Result: one repeated negative value pattern supported.** The 13 R51-approved official-train JSON files were reread; no other groups/splits or ProbLog payloads were requested. The exact negative value is not retained.

There are 10 negative answers across five network groups, and all 10 are exactly equal in memory: distinct negative values = 1, largest multiplicity = 10. Fit has 8 negatives across 4 groups; feasibility validation has 2 in WATER. Each group with negatives has exactly one distinct negative value. The outcome is consistent with a shared sentinel, but does not establish intent.

The paper (§3.3.2) and official repository README describe answers as probabilities; neither documents a negative sentinel. The identical value could still be a data-generation or export artifact. Next, test the 10 negative-answer queries against their own pinned ProbLog premises/evidence programs to determine whether the evidence is inconsistent/zero-probability. The original R51 FAIL remains unchanged.

No official validation/test, reserved custom-test groups, models, predictions, or benchmarks were accessed/run. No IDs, text, or exact answer values were saved.

Protocol: [`R53`](../../research/R53_QUITE_NEGATIVE_SENTINEL_PATTERN.md). Runner: [`audit_quite_negative_multiplicity.py`](../../scripts/audit_quite_negative_multiplicity.py). Primary references: Schrader et al. (2024), QUITE, ACL Anthology, §3.3.2; pinned official repository README (Data Fields).

R55 follow-up: full-network ProbLog reconstruction returned `InconsistentEvidenceError` for all ten repeated negative-answer cases (8 fit, 2 validation). This supports interpreting the common negative as an undefined-posterior marker in these train rows, while the corpus docs still omit that convention. See [R55](../quite_negative_evidence_replay_full_network_20261205_r1/README.md).

Reproduce:

```bash
python scripts/audit_quite_negative_multiplicity.py --output results/quite_negative_sentinel_diagnostic_20261205_r1/profile.json
(cd results/quite_negative_sentinel_diagnostic_20261205_r1 && sha256sum -c SHA256SUMS)
```
