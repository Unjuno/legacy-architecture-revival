# R10 generated path-finding mechanics audit

Status: **MECHANICS PASS ONLY; no model fit or H1/H2/H3 evaluation.** This archive contains project-generated examples only; no bAbI split files were read or copied. The independent verifier confirmed all graph and answer semantics on the two development splits.

## H/T/D/C/U boundary

- **H:** The new deterministic generator creates connected tree worlds with direction-labeled facts and unique paths for all ordered distinct node-pair queries.
- **T:** Generate 1,000 canonical-only train worlds and 500 validation worlds with paraphrase template IDs P1–P4, using disjoint seeds 20261220 and 20261221. Each world has a self-avoiding 2–3 edge route, two leaf distractors, five or six named locations, and all ordered distinct pairs as queries.
- **D:** Independent coordinate-derived path implementation must agree on every query; every graph must have `|E|=|V|-1`, unique coordinates, valid fact directions, and full ordered-pair query coverage.
- **C:** This is a deterministic project-authored grid-tree generator guided by Weston et al. Task 19 and the archived Facebook `PathFinding.lua`, not a complete generator reproduction. The validator uses saved coordinates only as an oracle.
- **U:** These examples only establish finite synthetic generator integrity. They say nothing about learned representation quality, real text, H1/H2/H3, or historical cause.

## Records and audit

| Split | Stories | Facts | Queries | Independent errors |
|---|---:|---:|---:|---:|
| Train | 1,000 | 4,514 | 25,140 | 0 |
| Validation | 500 | 2,246 | 12,460 | 0 |

Generator: `experiments/babi_task19/r10_generate.py`. Independent finite-semantics verifier: `scripts/verify_r10_generated_mechanics.py`. The verifier separately rebuilds shortest paths from saved coordinates, checks each fact's signed displacement, tree edge count, query coverage and payload uniqueness. Test generation was not invoked; no R10 model was fitted.

Reproduce the registered seed/count outputs into a fresh directory with:

```bash
python experiments/babi_task19/r10_generate.py --split train --count 1000 --seed 20261220 --output train.jsonl
python experiments/babi_task19/r10_generate.py --split validation --count 500 --seed 20261221 --output validation.jsonl
python scripts/verify_r10_generated_mechanics.py --input train.jsonl --split train
python scripts/verify_r10_generated_mechanics.py --input validation.jsonl --split validation
```

No official bAbI train, validation, or test records were used. The official Task 17 test remains closed; an accidental post-run diagnostic deviation is documented in the separate R9 result archive.
