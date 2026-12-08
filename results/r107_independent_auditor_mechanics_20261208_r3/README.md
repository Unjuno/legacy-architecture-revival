# R107 independent auditor mechanics — attempt 003

Status: **PASS_MECHANICS_ONLY; isolated fixture identity.** This reruns the data-free auditor mechanics after the reserved-seed integrity correction. The hand-authored record uses `fit/0/0`, outside both quarantined prototype namespaces. Its validator call requires `allow_nonregistered_fixture=True`. The full `generate_record` routine is not called.

## Reproduction

```bash
python scripts/check_r107_independent_auditor.py
python -m py_compile experiments/faustus_r107/auditor.py scripts/check_r107_independent_auditor.py
```

The runner checks 27 hand-authored path cases, canonical-byte parity, the hand-calculated Ref+Ref proposal, duplicate rejection, exact role-isomorphism mechanics, and one isolated provenance-manifest replay. The new replay validates manifest mechanics only; it is not an observation from the former `107xxx` or `307xxx` candidate schedules and is not semantic gold.

## H / T / D / C / U

- **H:** The independent auditor mechanics work on an isolated non-registered fixture identity without loading generator or DFA code.
- **T:** Execute path/Table-3 fixtures, role-isomorphic pair controls, and a manually authored sparse record/manifest with `fit/0/0`; use an explicit fixture-only audit option.
- **D:** `PASS_MECHANICS_ONLY`; 27 path cases and the fixture provenance replay pass; generator module remains absent from the auditor import path.
- **C:** This is one hand-authored fixture. It does not validate generator output, production seed ranges, semantic labels, or an independent source transcription.
- **U:** R107 has no active production seed namespace; full generation stays disabled. Source review and preregistration remain open.

The report and snapshots are hash-bound. Earlier attempt 002 is preserved but quarantined for reserved-ID overlap.
