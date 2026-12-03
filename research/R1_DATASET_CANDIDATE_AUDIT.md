# R1 candidate dataset audit: CLUTRR

Status: **candidate only; NOT_ADOPTED; no dataset downloaded or experiment run** (reviewed 2026-12-03).

## Why it fits the task

CLUTRR (Sinha et al., 2019) is a diagnostic benchmark for inductive relational reasoning from text. Its intended operation is to infer a kinship relation by composing relations stated across a short story. This aligns better with R1 marker passing than a generic classification corpus: it offers relation-path reasoning and relation-length slices. The authors describe transductive and inductive settings and explicitly warn that train/test template overlap can make the task easier to exploit syntactically.

Primary source: Koustuv Sinha, Shagun Sodhani, Jin Dong, Joelle Pineau, and William L. Hamilton, “CLUTRR: A Diagnostic Benchmark for Inductive Reasoning from Text,” arXiv:1908.06177 (2019), DOI [10.48550/arXiv.1908.06177](https://doi.org/10.48550/arXiv.1908.06177), [paper](https://arxiv.org/abs/1908.06177). Relevant paper sections to inspect before using a split: benchmark construction, experimental setup, and generalization results. The paper's abstract and introduction describe inferring unspoken family relations from short stories and testing systematic generalization.

Official implementation and dataset instructions: [facebookresearch/clutrr](https://github.com/facebookresearch/clutrr), default branch `main`, inspected at repository commit `d045fae289d3746503677ceed7631c999202501e` (2021-08-04). The README documents relation-length tasks and four settings. Its hardest listed configuration uses both `--holdout` and `--template_split`, intended to hold out relation patterns and AMT placeholders. The code exposes generator controls, but a command alone does not establish a reproducible frozen split; RNG behavior, template provenance, exact source files, and generated file hashes must be audited and recorded before confirmation.

## Rights and provenance

The official repository README and `LICENSE` identify CLUTRR as CC BY-NC 4.0. This is a non-commercial license, so it does not satisfy an unrestricted open research/data release. The repository's README links pre-generated paper data on Google Drive. The code also references remotely obtained MTurk placeholder templates; the repository tree does not contain those template data files. Their independent provenance, license coverage, and redistribution terms were not verified. Public availability is not treated as permission to redistribute.

Accordingly, do not copy CLUTRR text, templates, generated examples, or pre-generated files into this repository. A future non-commercial local use would still require a documented provenance/terms review, and generated artifacts must not be published until rights coverage is clear. A cleaner next step may be to implement an independently authored synthetic kinship generator with disjoint relation-composition patterns, entity names, and surface templates, and label it synthetic. That would not be a CLUTRR reproduction or real-data confirmation.

## Research decision

CLUTRR is a **task-design reference**, not an adopted confirmatory dataset at this time. The primary blockers are its NC-only license for an openly released project and unresolved rights/provenance of linked templates and pre-generated data. It can inform the R1 evaluation dimensions (path length, relation-pattern holdout, template holdout), but any result on a project-authored generator must be reported as synthetic and separately from real-data evidence.

Before reconsidering adoption, record: (1) intended use and distribution terms; (2) exact dataset/template artifact and checksum; (3) license and provenance for every component; (4) train/validation/test construction and leakage audit; (5) generator code/version and all seeds; (6) whether any remote data retrieval occurs. No evaluation threshold may be changed after opening the confirmatory holdout.

## Reproduction and source notes

- Official README: `Transductive and Inductive Setting`, `Usage`, and `License` sections. It states patterns can be held out with `--holdout` and AMT placeholders split with `--template_split`; its example command also uses `--unique_test_pattern`.
- Official generator source: `clutrr/generator.py`, especially template loading and pattern split logic. The repository's code links to external template data, so source availability does not imply all inputs are present.
- Official license: `LICENSE`, CC BY-NC 4.0.
- API metadata and tree inspected 2026-12-03. Network access used only to inspect public metadata/source; no data payload was downloaded.

