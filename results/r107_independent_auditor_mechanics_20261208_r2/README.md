# R107 independent auditor and duplicate mechanics — attempt 002

Status: **PASS_MECHANICS_ONLY; data-free.** This extends attempt 001 with exact role-colored duplicate filtering and a hand-authored non-registered record+manifest replay. No registered records, labels, model, or predictions were created; generator code was not imported or called.

## Reproduction

```bash
python scripts/check_r107_independent_auditor.py
python -m py_compile experiments/faustus_r107/auditor.py scripts/check_r107_independent_auditor.py
```

Added hand-authored records encode the same directed labeled graph under a node relabeling and a control graph with a changed edge label. The independent auditor returns a role-preserving VF2 mapping for the isomorphic pair, rejects the changed-label control, and reports only the expected duplicate pair across the three split-named records. WL hashes act only as candidate prefilters; exact directed, multiedge-aware VF2 makes the duplicate decision. NetworkX 3.7 emits the directed-WL version warning noted in the earlier result.

The original 27 path cases, canonical-byte parity, Ref+Ref class fixture, duplicate-fact rejection, and no-generator/no-DFA import assertion continue to pass. A hand-authored 80-node sparse graph and manifest now pass `audit_generated_record`, including RNG replay, ten witness paths, noise draws, node permutation, canonical hashes, and planted candidate presence. The fixture uses the draft's fit seed range only to satisfy protocol shape; it is a manually constructed mechanics artifact, not an output from `generate_record` and not a registered row. It does not validate generator behavior or independently confirm source semantics. The auditor and regex reference still share primary-source semantics; no semantic gold claim is made. See `report.json` and `SHA256SUMS`.

## H / T / D / C / U

- **H:** A separate role-colored duplicate auditor detects node-relabelled copies while preserving origin/target role, edge direction, and exact relation labels.
- **T:** Compare a hand-authored graph pair under a node bijection and a same-shape edge-label control; run the prior auditor mechanics fixtures plus an independently assembled record+manifest replay.
- **D:** `PASS_MECHANICS_ONLY`; the isomorphic pair is flagged, the changed-label pair is not, path/canonical/label fixtures pass, and the hand-authored manifest replay returns 160 facts and ten witnessed paths.
- **C:** Small fixtures do not establish collision rates, full 1,500-record runtime, or every multiedge edge case. The input and label specifications remain the same transcription as the generator.
- **U:** No generator-produced record, registered split/corpus audit, model experiment, semantic validity, external source review, or full-route budget is established. R107 remains `NOT_PREREGISTERED`; H3 `NOT_RUN`.
