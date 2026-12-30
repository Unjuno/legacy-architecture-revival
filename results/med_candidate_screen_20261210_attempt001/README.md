# MED candidate source screen — attempt001

Date: 2026-12-10. Status: **CONDITIONAL_CANDIDATE; NO PAYLOAD; NO EXPERIMENT.**

This attempt records a metadata/primary-paper screen of the Monotonicity Entailment Dataset (MED). It intentionally stores no dataset file, sample row, model output, or label. The paper's published illustrative examples and aggregate results were visible while reading the paper, but no released MED TSV was fetched or analyzed.

## Findings

- The primary paper is Yanaka et al. (2019), *Can Neural Networks Understand Monotonicity Reasoning?*, DOI `10.18653/v1/W19-4804`, ACL Anthology `W19-4804`. Its abstract says models trained on SNLI/MultiNLI score below 55% on the new test set, with particular difficulty on downward reasoning; this is prior-paper evidence, not a reproduced result.
- The official release README at `verypluming/MED`, commit `860ba36ce95ecba9f1ebe348d3d8cf1b3cba435a`, reports 5,382 examples in `MED.tsv`: 4,068 crowd-origin examples and 1,314 paper-origin examples. The repository also lists `MED_ver_1.tsv`; its content/count was not checked. The paper's §3.2 accounts for the 1,314 paper items as 1,184 from 11 linguistics publications, 93 from GLUE Diagnostic, and 37 from FraCaS.
- The primary paper §3.1 describes PMB sentence selection, polarity computation, crowd substitutions, and worker validation. §3.2 describes paper/public benchmark material. This is a richer natural-language monotonicity task than R75's authored template-to-primitive-edge endpoint, but it does not directly test Norvig's marker-path candidate-collision stage.
- The repository README states CC BY-SA 4.0, while expressly retaining applicable copyright for examples from published work. The primary paper says crowd examples start from PMB sentences and the paper subset includes external publications/benchmarks. Exact row-level permissions are therefore unresolved.
- The official README links `MED.tsv` and `MED_ver_1.tsv` but documents no independent train/dev/test or source-group split. MED was published as a public evaluation set in 2019; any use against pretrained models has exposure/contamination risk.

## Decision and next gate

MED is a conditional Natural Logic adjunct, not a replacement for the closer FAUSTUS-aligned R75 candidate. Do not access its payload until a source-specific rights review, exact subset definition, premise/source-group and swap-pair leakage plan, and a frozen parser→scope→alignment→lexical evidence→composition→answer path are recorded. The paper-origin subset is not cleared by this screen; even crowd-only use needs PMB source terms verified. A public MED evaluation is exploratory unless an untouched confirmation source can be established.

No H1/H2/H3, task quality, efficiency, historical-cause, or rights conclusion is established. See the [research screen](../../research/MED_MONOTONICITY_CANDIDATE_SCREEN_20261210.md).
