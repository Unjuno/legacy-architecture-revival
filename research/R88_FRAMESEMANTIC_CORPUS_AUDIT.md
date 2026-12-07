# R88 frame-semantic corpus candidate audit

Date: 2026-12-07. Status: **metadata/source audit only; no corpus payload opened.** This follows R87's pre-data rejection: its hand-authored controlled grammar gave the frozen cue parser exact 72/72 edge recovery, so it could not test H1.

## Candidate 1: FrameBench

Primary paper: Yano and Sasano (2026), “FrameBench: A Language Understanding Benchmark Based on Frame Semantics,” *Findings of EMNLP 2026*, pp. 42819–42833, DOI [10.18653/2026.findings-emnlp.2012](https://doi.org/10.18653/2026.findings-emnlp.2012), arXiv [2609.03370v1](https://arxiv.org/abs/2609.03370). Relevant sections: §3.1–3.3 (paper pp. 3–4) define the contextual frame discrimination task, generation and native-speaker checks; Tables 1–3 (pp. 4–5) give dataset counts and model results. The paper describes an English release with 731 final items from 800 frame pairs and 407 unique lexical units; its high-quality filtered English subset has 599 items. Each item asks a frame-targeted question over base and expanded sentence pairs. Three annotators judge answer agreement and acceptability. The paper reports small-model difficulty and strong results from larger models. The task tests contextual frame interpretation, but it does not annotate the source-to-referent view, violated role constraint, or repair decision required for FAUSTUS View Application.

The public repository is [SasanoLab/FrameBench](https://github.com/SasanoLab/FrameBench). Its README says FrameNet-derived frame knowledge is not distributed. The GitHub API reports no recognized repository license. Hugging Face metadata for [English FrameBench](https://huggingface.co/datasets/cl-nagoya/FrameBench) reports one public, ungated train split of 731 rows and fields for lexical unit, question, four sentences, and three annotators' answer/quality judgments, but its dataset card has no license declaration. **Do not download or use the English payload unless reuse rights are clarified.**

The [Japanese FrameBench card](https://huggingface.co/datasets/cl-nagoya/jFrameBench) declares Apache-2.0 and reports 549 rows, but it exposes the same question/sentence/judgment schema without explicit frame/role graph annotations. It may be a natural semantic stress set after a separate data-rights and task-fit review; it is not a direct FAUSTUS graph benchmark. We did not inspect either Parquet file, example row, or FrameNet source file.

## Candidate 2: FrameNet frame-semantic parsing

Garat, Moncecchi, and Wonsever (2025), “Exploring In-Context Learning for Frame-Semantic Parsing,” arXiv [2507.23082v1](https://arxiv.org/abs/2507.23082). §2 describes FrameNet's frame definitions, frame elements, target, and annotated examples; §3.1 distinguishes frame-semantic parsing, frame/target identification, and argument identification; §4.3 uses 150 examples for prompts and 100 held-out evaluation examples, with a separate 400-example Killing-frame setup for one experiment. The annotations provide natural-language spans and frame/role labels, which could support a text-to-typed-graph acquisition study. The paper does not study context-specific source-to-referent view mappings or repairs of violated role constraints. Its experiments use hosted LLM services; this project would not use those calls or treat the reported values as our measurements.

This candidate merits **license and split audit only**. The paper points to the Berkeley FrameNet corpus and its XML, but neither the paper nor the inspected metadata established reuse/redistribution rights for the corpus files. Do not download or redistribute FrameNet payloads until the official terms, permitted research use, and output-sharing constraints are documented. FrameNet's human-annotated frame/role structure is a closer graph target than FrameBench, but it may only test a broader frame-semantic parsing component, not full View Application.

## Decision and next step

- R87 controlled-language H1: **REJECTED BEFORE DATA** because A-v1 is exactly correct on every template the generator would instantiate. H1/H2/H3 are `NOT_RUN`.
- English FrameBench: **PARKED** pending a license; moreover, it lacks explicit typed graph/view-repair targets.
- Japanese FrameBench: **CONDITIONAL SEMANTIC STRESS SET**, not a direct FAUSTUS task; its license field is Apache-2.0, but graph-target fit remains weak.
- FrameNet FSP: **ADVANCE TO LICENSE/SPLIT AUDIT ONLY**. Next inspect official corpus terms and source-disjoint split options without requesting example rows. If licensed rows can be used, preregister a narrow text-to-frame/role graph task with an independently implemented classical cue parser and require its adequacy gate before fitting or evaluation. Keep View Application claims separate.

Reproduce the metadata-only audit with `python scripts/audit_framebench_metadata.py --output <path>`. The output contains repository/card metadata only, not corpus examples. Full output and hashes are in [the R88 archive](../results/framebench_candidate_audit_20261207_r1/README.md).
