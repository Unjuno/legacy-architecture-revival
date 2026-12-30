# R12 generated path-cue and offset mechanics archive

**Status: MECHANICS PASS; model feasibility NOT_RUN.** The independent finite-semantics and character-offset audit reports zero errors for 200 train and 400 validation worlds. No test member was generated.

- Train: seed `2026120410`, 18,270 relation rows, including canonical plus eight structured cue sentences per directed edge; 6,312 all-pairs queries.
- Validation: seed `2026120411`, 3,998 relation rows over four held-out cue templates; 12,266 queries.
- Names use a fresh 12-item room vocabulary. No bAbI, R10 or R11 examples are used.
- Each fact stores subject/object character ranges and the exact interval between entity mentions. The verifier checks exact rendered sentence, direction-to-grid geometry, every offset, that the directional word lies inside the pooled span, complete edge coverage, and all coordinate-derived gold paths.
- `mechanics_verification.json` is a zero-error PASS and confirms no test member. `attempts.jsonl` preserves two verifier-only false positives and the corrected PASS; neither failure caused model fitting or data selection.

Reproduce:

```bash
python experiments/path_cue_h1/r12_generate.py --split train --count 200 --seed 2026120410 --output results/r12_generated_mechanics_20261204_r1/train.jsonl
python experiments/path_cue_h1/r12_generate.py --split validation --count 400 --seed 2026120411 --output results/r12_generated_mechanics_20261204_r1/validation.jsonl
python scripts/verify_r12_mechanics.py --run results/r12_generated_mechanics_20261204_r1
sha256sum -c results/r12_generated_mechanics_20261204_r1/SHA256SUMS
```

This archive establishes only synthetic generator and cue-span integrity. It is not H1/H2/H3 evidence, natural-language generalization, or a runtime result.
