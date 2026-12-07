# R87 preliminary symbolic-cue template audit (A-v0)

Status: **DESIGN AUDIT ONLY; no benchmark corpus rows or model outputs.** This preliminary cue-rule revision was applied to the 72 project-authored template strings. It is not train/development performance and was later replaced after a simple audit exposed substring-matching false cues.

- Relation accuracy: 66/72 (91.67%).
- Source-direction accuracy: 71/72 (98.61%).
- Exact directed-edge accuracy: 66/72 (91.67%).
- By relation: I 11/12; D 12/12; S 12/12; C 11/12; F 10/12; V 10/12.

The six exact misses were I family 5, C family 6, F families 9 and 11, and V families 0 and 5. This audit is preserved as an early, imperfect baseline iteration; it is superseded by audit r2 using word-boundary cues and the corrected phrase inventory. Do not use A-v0 for any H1 run.

Reproduce the original output from the repository root:

```bash
python scripts/audit_r87_cue_baseline_v0.py
```

`template_audit.json` is the initial output and `reproduced_audit.json` is the rerun from archived source; they match byte-for-byte. `source_hashes.json` binds the archived baseline, template manifest and audit script.
