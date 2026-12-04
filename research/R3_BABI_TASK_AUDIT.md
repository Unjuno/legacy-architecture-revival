# R3 candidate audit: bAbI relational and path tasks

Status: **source and rights gap resolved; split payload not yet analyzed or scored** (2026-12-04). This audit follows the finding that the project-authored R3 scaffold is too easy for an informative representation study.

## Candidate and provenance

- Weston et al. (2015), [*Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks*](https://arxiv.org/abs/1502.05698), arXiv:1502.05698. The paper defines 20 generated question-answering tasks with supporting facts; the task descriptions and examples in the benchmark section identify Task 17 as positional reasoning and Task 19 as path finding. The examples use short declarative facts and explicit questions. These are synthetic, controlled tasks rather than natural-document QA.
- Hugging Face dataset card [`facebook/babi_qa`](https://huggingface.co/datasets/facebook/babi_qa) inspected at immutable revision [`021d7aeb7307b7856dd0632f92827bc607dc2f1b`](https://huggingface.co/datasets/facebook/babi_qa/tree/021d7aeb7307b7856dd0632f92827bc607dc2f1b). Card metadata declares `cc-by-3.0`; its “Dataset Curators” section names Facebook Research authors and repeats “Creative Commons Attribution 3.0 License”. This is a repository card assertion, not a substitute for checking the original source archive's notice before release. No payload was fetched. Cite the original task paper and retain dataset attribution.
- The Hub revision's `dataset_infos.json` reports `en-10k-qa19` as 10,000 train and 1,000 test examples; `en-valid-10k-qa19` reports 9,000 train, 1,000 validation and 1,000 test; `en-10k-qa17` reports 1,250 train and 125 test. The builder's `_LICENSE` repeats CC BY 3.0 and its `ZIP_URL` points at `http://www.thespermwhale.com/jaseweston/babi/tasks_1-20_v1-2.tar.gz`. A read-only HEAD request returned 404 on 2026-12-04. The old source website redirects to a Meta resource page. These are metadata checks only; no story/question/answer text was accessed.
- The Hugging Face repository itself contains `babi_qa.py` and `dataset_infos.json`, not the dataset payload. The old builder's source URL is not currently usable. The dataset viewer parquet endpoint also returned HTTP 501 during this audit. A mirror must not be used until its files can be tied to the pinned source revision and its rights are established. Exact content hashes and feature-extraction costs are therefore NOT_RUN.

## Fit to this project

Task 17 tests positional relations between entities; Task 19 asks for a direction sequence through a small spatial graph. Both can be converted into explicit nodes/edges and evaluated with an interpretable graph runtime. Task 19 naturally supports a matched comparison of marker propagation, breadth-first search, and a small direct QA model. This can test a narrow H3 question: whether a source-inspired marker mechanism has an advantage over BFS or a lightweight baseline on this particular graph-query task. It does not alone test representation revival or historical causation.

A separate H1 path could compare a strong deterministic parser with a modern teacher-derived graph on a predeclared paraphrase/format-shift set. The canonical bAbI templates may be trivially covered by a competent parser, as was the previous scaffold. A ceiling-level A on development disqualifies H1 for that condition; do not weaken A. Task 17 may be a better H1 fit if an independently authored, meaning-preserving surface transformation creates a genuine representation challenge, but that requires a new protocol and a validation-only feasibility audit.

## Limitations and controls needed

- Tasks are generated and highly templatic; held-out generated examples do not establish natural-language generalization.
- Task 19 path finding may reduce to graph search, while Norvig's FAUSTUS marker passing targets text inferencing and its source itself discusses search alternatives. A result may test operation costs for graph reachability/path reconstruction, not the general FAUSTUS architecture.
- The paper's results and later models should not be treated as an independent replication of the proposed marker implementation. Publish an exact task/subset, item hashes, run seeds, and full input-to-answer cost.
- Compare on the same parsed graph for mechanism-only timing and on raw story/query for end-to-end timing. Report graph extraction separately, avoid mixing Python object overhead with operation counts, and measure build/index costs.
- Candidate evaluation must include all questions in the chosen split; no selective handling of difficult path lengths. Split by story/world seed if available and prevent duplicate stories between train/development/test.

## Decision

Retain bAbI Task 19 as a **rights-cleared narrow H3 candidate**, subject to a task-fit and comparator-feasibility audit before a confirmatory protocol. The prior audit treated the missing direct-source archive as a remaining rights blocker. A later primary-source check resolved that blocker; details are appended below. The older source-failure observations are retained as historically accurate, but the categorical statement that data use should remain blocked is superseded. This audit remains candidate triage, not experimental evidence or an architecture success.

## Rights and source recovery addendum (2026-12-04)

The original loader's tarball URL remains unavailable directly, but an Internet Archive CDX query found seven captures from 2016–2023. The 2023-06-02 capture of the exact original URL returned HTTP 200 with 15,719,851 bytes and original Last-Modified 2023-04-27. The retrieved gzip archive has SHA-256 `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898` and includes `tasks_1-20_v1-2/LICENSE.txt` and `README.txt`.

Only those two root metadata files and the member-name list were inspected. `LICENSE.txt` identifies “bAbI tasks data”, Copyright (c) 2015-present Facebook, Inc., and reproduces the Creative Commons Attribution 3.0 Unported license. This is an explicit data license inside the source archive, distinct from the BSD license covering the generator software. The archived license text is copied to [`data/third_party/babi_v1.2/LICENSE.txt`](../data/third_party/babi_v1.2/LICENSE.txt); the tarball and source metadata are preserved in [`data/third_party/babi_v1.2/`](../data/third_party/babi_v1.2/README.md).

The rights conclusion is corroborated by the pinned Facebook-author dataset repository [`facebook/babi_qa`](https://huggingface.co/datasets/facebook/babi_qa/tree/021d7aeb7307b7856dd0632f92827bc607dc2f1b): its dataset card names the Facebook Research curators and declares CC BY 3.0, while its loader's `_LICENSE` field is passed as the dataset's license metadata. The pinned repository contains the loader and metadata, not the payload; it points to the same original tarball URL. The original Weston et al. paper (arXiv:1502.05698, DOI 10.48550/arXiv.1502.05698) identifies `fb.ai/babi` as the public task release and the Facebook repository as the generator source. These source records plus the archive's embedded license support using and redistributing the released data under CC BY 3.0 with attribution. Attribute Facebook, Inc. and bAbI tasks v1.2, cite Weston et al., link CC BY 3.0, mark transformations, and do not imply endorsement.

No train/validation/test member has been opened or evaluated. Before doing so, first register a validation-only task-19 feasibility and extraction audit; keep the test split unopened until task semantics, the baseline and full-path measurements are frozen.
