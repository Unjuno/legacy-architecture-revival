# R107 independent auditor and duplicate mechanics — attempt 002

Status: **PASS_MECHANICS_ONLY; data-free.** This extends attempt 001 with exact role-colored duplicate filtering. No registered records, labels, model, or predictions were created.

## Reproduction

```bash
python scripts/check_r107_independent_auditor.py
python -m py_compile experiments/faustus_r107/auditor.py scripts/check_r107_independent_auditor.py
```

Added hand-authored records encode the same directed labeled graph under a node relabeling and a control graph with a changed edge label. The independent auditor returns a role-preserving VF2 mapping for the isomorphic pair, rejects the changed-label control, and reports only the expected duplicate pair across the three split-named records. WL hashes act only as candidate prefilters; exact directed, multiedge-aware VF2 makes the duplicate decision. NetworkX 3.7 emits the directed-WL version warning noted in the earlier result.

The original 27 path cases, canonical-byte parity, Ref+Ref class fixture, duplicate-fact rejection, and no-generator/no-DFA import assertion continue to pass. This does not exercise the exact 80-node split shape or a full corpus audit. The independent auditor and regex reference still share the primary source semantics; no semantic gold claim is made. See `report.json` and `SHA256SUMS`.

## H / T / D / C / U

- **H:** A separate role-colored duplicate auditor detects node-relabelled copies while preserving origin/target role, edge direction, and exact relation labels.
- **T:** Compare a hand-authored graph pair under a node bijection and a same-shape edge-label control; run the prior auditor mechanics fixtures.
- **D:** `PASS_MECHANICS_ONLY`; the isomorphic pair is flagged, the changed-label pair is not, and path/canonical/label fixtures still pass.
- **C:** Small fixtures do not establish collision rates, full 1,500-record runtime, or every multiedge edge case. The input and label specifications remain the same transcription as the generator.
- **U:** No registered split/corpus audit, model experiment, semantic validity, or full-route budget is established. R107 remains `NOT_PREREGISTERED`; H3 `NOT_RUN`.
