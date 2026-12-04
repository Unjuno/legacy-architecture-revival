# R11b generated path-cue mechanics archive

**Status: MECHANICS PASS; model feasibility NOT_RUN.** An independent finite-semantics audit reports zero errors across fresh train and validation worlds. No test member exists.

## Frozen splits

- Train: seed `2026120406`, 200 worlds, 17,910 relation sentence rows (canonical plus eight structured cues per directed edge), and 6,066 all-pairs queries.
- Validation: seed `2026120405`, 400 worlds, 4,004 relation rows over four held-out templates, and 12,286 all-pairs queries.
- R11 r1's train seed, validation seed, outputs and validation records are excluded. No bAbI records or R10 data/generator are used.

The reduced training count was registered after R11 r1 spent 1,640.15 CPU seconds encoding its 1,200-story train set. R11 r1 was invalidated by a relation-direction convention error; the new executor and independent verifier are corrected. The R11b candidate runner is frozen in commit `30eccc6` and must additionally prove O=100% before interpreting model route metrics.

Reproduce:

```bash
python experiments/path_cue_h1/r11_generate.py --split train --count 200 --seed 2026120406 --output results/r11_generated_mechanics_20261204_r2/train.jsonl
python experiments/path_cue_h1/r11_generate.py --split validation --count 400 --seed 2026120405 --output results/r11_generated_mechanics_20261204_r2/validation.jsonl
python scripts/verify_r11b_mechanics.py --run results/r11_generated_mechanics_20261204_r2 --train-seed 2026120406 --train-count 200 --validation-seed 2026120405 --validation-count 400
sha256sum -c results/r11_generated_mechanics_20261204_r2/SHA256SUMS
```

This archive verifies only synthetic world and gold-route integrity. It is not an H1/H2/H3 result, natural-language evidence, runtime measurement, or historical-cause finding.
