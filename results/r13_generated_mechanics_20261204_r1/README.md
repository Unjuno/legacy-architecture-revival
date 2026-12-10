# R13 generated-world mechanics screen

**Status: PASS_MECHANICS_ONLY; MODEL_NOT_RUN.** This archive contains project-generated StepGame-style chains, not an official StepGame dataset result. No official released train, validation, test, or Hugging Face dataset records were read. No test examples were generated.

## Registered question and current decision

R13 asks whether a learned contextual relation representation can improve held-out-template multi-hop spatial QA over a fixed lexical relation cue baseline while both use the same fixed vector/path executor (H1). H2 (attention-free deployment after representation compilation) and H3 (classical executor versus a lightweight learned reasoner) remain separate and are not tested in this archive.

This cycle generated mechanics inputs only. Train and validation answers were independently recomputed from a second coordinate implementation and by graph-path composition for every ordered entity pair in every story. The fixed executor matches all recorded one-query-per-story gold labels. This verifies the generator and O diagnostic, not a learned candidate or H1.

## H/T/D/C/U

- **H:** R13 H1 as registered in research/R13_STEPGAME_H1_PLAN.md. Current H1 status: **NOT_RUN**; no baseline or model has been scored.
- **T:** 5,000 train stories and 1,000 validation stories, with exactly 1,000/200 stories at each hop count k=1–5. Every story has one randomly chosen pair query. Eight source-aligned unit-direction relations compose along a unique chain. Relation templates are held out by stable source helper/index partition.
- **D:** Mechanics gate requires all generated sentence/template associations and gold answers to verify, O=100%, exact split/hash integrity, and no test creation. **PASS**: all conditions met. Model candidate gate (B≥0.85 validation and O=1.0) has not been evaluated; therefore the registered test gate has not opened.
- **C:** The generated entities are single uppercase letters; text comes from a finite crowdsourced template inventory. Seven manually identified direction/argument defects were excluded before generation. No noise, open-world text, human-authored evaluation, or official benchmark score is included.
- **U:** One pinned source-template revision, one random generation seed per split, clean chains, and one fixed vector executor. No model-quality, end-to-end inference cost, peak memory, energy, H2/H3, or historical-cause result is available.

## Execution and independent audit

Pinned implementation commit for the generator: 30fdc43fddb17289295c97c3f13441b98198c439; generator SHA-256 b48093cfef620ac623361808acd14a8962a77a0c4be16cc9cfc3d71f4c0cf7f9. Python 3.12.14 on Linux x86_64. The attributed template snapshot and frozen manifest are in the repository. The train/validation generator has no test option and refuses to overwrite outputs.

Commands:

    python scripts/generate_r13_worlds.py --split train --output results/r13_generated_mechanics_20261204_r1/train
    python scripts/generate_r13_worlds.py --split validation --output results/r13_generated_mechanics_20261204_r1/validation
    python scripts/verify_r13_worlds.py --input results/r13_generated_mechanics_20261204_r1/train
    python scripts/verify_r13_worlds.py --input results/r13_generated_mechanics_20261204_r1/validation
    python scripts/verify_r13_template_manifest.py

| Split | Stories | Edges | O query accuracy | Exhaustive ordered-pair path checks | Question labels |
|---|---:|---:|---:|---:|---|
| Train | 5,000 | 15,000 | 100% (5,000/5,000) | 90,000 | above 575; below 545; left 574; overlap 217; right 586; lower-left 639; lower-right 643; upper-left 619; upper-right 602 |
| Validation | 1,000 | 3,000 | 100% (1,000/1,000) | 18,000 | above 116; below 116; left 121; overlap 43; right 126; lower-left 131; lower-right 109; upper-left 120; upper-right 118 |

The independent verifier reconstructs exact template rendering from the frozen inventory, checks all edge directions and coordinates, rebuilds the undirected query graph with sign reversal, and checks route displacement against coordinates for every ordered pair. It also verifies each saved question and gold answer. Independent audit output is retained alongside each data file.

## Reproduction and archive hashes

Seeds: train 2026120402; validation 2026120403. Reserved-test source IDs remain in the manifest, but there is no reserved-test world file. Metadata and per-split hashes:

| File | SHA-256 |
|---|---|
| train stories.jsonl | 323471eff9996a59bccd1c6a2e3bd83dc1289a526a764fabc2c3e8c840453bda |
| train metadata.json | d6a2eb6a061c6b0b89377c66d1d862281c60fe940d852a4323b91c6bb73a423c |
| train independent_audit.json | e4139d5fa8aa0676bc865a8ce46f47ed8212218db70656ebee237566ec12bcbb |
| validation stories.jsonl | 6804917cfc013676bc259d361c752df8479aa9101de38773f799a8a4686fda88 |
| validation metadata.json | 17684671660e329780d21b9f8d1cc7f6849ef0dd730eb8ae2c6ac3fc6cf6ec83 |
| validation independent_audit.json | 959a3eaea4bcd89e2da37330ca7f02cb5a1914dcadf0e3f873cb2dc34c51b57a |

## Next work

Implement and freeze the lexical cue baseline and frozen DistilBERT marker-state relation classifier using only these train/validation files. Record checkpoint/tokenizer digests and full feature-extraction costs. Keep test generation unavailable until the model candidate gate passes. This mechanics PASS is not H1 evidence and does not close the overall research goal.
