# R11 generated path-cue mechanics archive

**Status: MECHANICS PASS; model feasibility NOT_RUN in this archive.** The independent finite-semantics audit reports zero errors for 1,200 train and 400 validation stories. No test story was generated. The initial generation failure before data write is preserved in `attempts.jsonl`.

## Frozen input provenance

The generator and R11 cue families were committed in `2fcb32f`; a canonical-variant tuple-order correction was committed in `fc387d7` before data generation. The mechanics verifier was committed in `2fcb32f`. The fixed records use train seed `2026120401` and validation seed `2026120402`; neither bAbI examples nor R10 generation code/data were read. The later feasibility runner is frozen separately in commit `79ac3cb`.

## Contents and audit

- `train.jsonl`: 1,200 generated worlds, 107,874 relation rows (canonical plus eight structured forms per directed edge), 36,732 ordered-pair path questions.
- `validation.jsonl`: 400 fresh worlds, 4,028 relation rows over four disjoint cue templates, 12,420 ordered-pair path questions.
- `mechanics_verification.json`: independent coordinate-derived edge/path audit; PASS, zero errors. It also verifies that no `test.jsonl` member exists.
- `environment.json`: Python/platform and committed input provenance.
- `attempts.jsonl`: generation failure and successful corrected run.

Reproduce with:

```bash
python experiments/path_cue_h1/r11_generate.py --split train --count 1200 --seed 2026120401 --output results/r11_generated_mechanics_20261204_r1/train.jsonl
python experiments/path_cue_h1/r11_generate.py --split validation --count 400 --seed 2026120402 --output results/r11_generated_mechanics_20261204_r1/validation.jsonl
python scripts/verify_r11_mechanics.py --run results/r11_generated_mechanics_20261204_r1
sha256sum -c results/r11_generated_mechanics_20261204_r1/SHA256SUMS
```

This archive establishes only generated-mechanism integrity. It is not an H1/H2/H3 result, natural-language generalization evidence, runtime measurement, or historical-cause finding.
