# bAbI Task 16 English train-only candidate audit r1

**Status: PARKED_SOURCE_DATA_DISCREPANCY. No model fit, validation, test, or architecture result.** Only `tasks_1-20_v1-2/en/qa16_basic-induction_train.txt` was read; test and validation remain unopened. An accidental 20-line Hindi train preview while locating the English directory is separately documented below.

## Profile and source/data check

- 1,000 stories/questions, 9 facts per story; five names, four classes, four colors; three surface templates.
- 330/1,000 stories assign multiple colors to members of the same class.
- 86/1,000 query stories have multiple distinct same-class candidate colors (71 with two and 15 with three). All gold answers occur among candidates.
- Every annotation has a class/class/property witness for the gold answer. But support IDs equal the complete set implied by the archived official generator in only 881/1,000 stories.
- The referenced `Induction.lua` at Facebook archive commit `ccd8fd6af76d35346109e7bb5f7de9138d055e01` appears to assign one color per animal class and include all same-class actors as support. Source SHA-256: `03059ab19135b365e2c41ddf315e011e9c65090021d3ad69b642e010f4fa7e1f`.

The released corpus and reference source therefore differ in semantics on train. The public generator history contains only initial release `d26e56c` and Torch-class migration `c14e4d5`; their `generate_story` logic is materially identical. The public history does not explain the mismatch. It may reflect another generator/release path or a data issue; the audit cannot establish which. Task 16 is parked until the actual release generator/version and target semantics are authenticated. No validation/test member was accessed, and this is not evidence about any architecture.

## Access history and provenance

The original English train member is under Facebook, Inc. CC BY 3.0; see [`data/third_party/babi_v1.2/README.md`](../../data/third_party/babi_v1.2/README.md). The first train-only lookup accidentally opened 20 lines from Hindi `hn` train; no Hindi test member was opened. The English train profile was run after that discovery. The archive/member SHA-256 and access boundary are in `summary.json`.

## Reproduction

```bash
python scripts/audit_babi_task16_train.py --out results/babi_task16_train_audit_20261205_r1/summary.json
```

Summary SHA-256: `2b5131c8df868aa360031046b06d27974955bafd1f3643369966c326eab61810`

Script SHA-256: `84931f76e94f9e6af6061a7af1ef6d7a0467c07a8794f3a2c3ec05666c6efe37`
