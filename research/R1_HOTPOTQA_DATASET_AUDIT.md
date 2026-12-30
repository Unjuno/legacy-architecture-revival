# R1 candidate dataset audit: HotpotQA

Reviewed: 2026-12-03. Decision: **ADOPT for an exploratory external text-evidence retrieval pilot; not yet a confirmatory test of learned graph extraction or full FAUSTUS.** No dataset payload has been downloaded for this audit.

## Why it fits

HotpotQA is an externally authored multi-hop QA dataset built from English Wikipedia and crowd-written questions. Yang et al. report 113,000 question-answer pairs, supporting facts at sentence level, and both bridge and comparison question types. The task is not constrained to an existing knowledge-base schema. The authors state that workers receive multiple supporting documents and create questions requiring reasoning over the documents. This makes it a substantially closer external text task than a project-authored graph generator.

Primary source: Yang et al. (2018), “HotpotQA: A Dataset for Diverse, Explainable Multi-hop Question Answering,” EMNLP 2018, DOI [10.18653/v1/D18-1259](https://doi.org/10.18653/v1/D18-1259), [ACL Anthology record](https://aclanthology.org/D18-1259/). See the abstract and dataset construction sections for the 113K count, crowdsourced question construction, bridge/comparison types, and sentence-level supporting facts.

## Provenance and license

The [official HotpotQA homepage](https://hotpotqa.github.io/) explicitly states that the dataset is distributed under **CC BY-SA 4.0**. It lists the training set (535 MB), distractor development set (44 MB), and full-wiki evaluation files. The [official repository README](https://github.com/hotpotqa/hotpot/blob/master/README.md) documents the JSON fields (`question`, `answer`, `supporting_facts`, `context`) and explicitly distinguishes the dataset's CC BY-SA 4.0 terms from the repository code's Apache 2.0 license. The [official processed-Wikipedia documentation](https://hotpotqa.github.io/wiki-readme.html) separately says the processed corpus used for full-wiki evaluation is also CC BY-SA 4.0 and describes its 2017 Wikipedia source and processing.

This explicit dataset-level license and source documentation are sufficient to use HotpotQA in a pilot with required attribution and share-alike handling. They do not license the research repository's other contents automatically. Because this project's overall license has not been selected, the pilot must not commit raw HotpotQA text or the processed Wikipedia corpus. Record the exact source URLs, retrieved file hashes, and license notices in a local manifest; publish code and aggregate/derived artifacts only with an explicit CC BY-SA 4.0 notice and attribution, after reviewing whether each artifact is adapted dataset material.

The official distractor test file is published without answers and supporting-fact labels. The official train and distractor development files have labels, but development is public and heavily used by prior work. Results on it must be called a public benchmark pilot/replication, not a blind or independent confirmation. A later confirmatory evaluation needs an untouched, predeclared split or the official held-out evaluation route.

The dataset creator also publishes the `hotpotqa/hotpot_qa` repository on Hugging Face, whose card carries `cc-by-sa-4.0`. The pilot pins revision `1908d6afbbead072334abe2965f91bd2709910ab` and the file `distractor/validation-00000-of-00001.parquet`; this is a fixed mirror/export of the distractor validation split. The original CMU-hosted JSON endpoint returned HTTP 403 to a metadata-only HEAD request from this environment. The pinned Hub revision is used to avoid relying on mutable `main`.

## Task fit and limits

The primary pilot is limited to retrieving the two supporting document titles for **bridge** questions from the ten paragraphs supplied in the distractor setting. The graph will be built only from those input paragraphs and their titles. Gold supporting facts are evaluation labels, never graph-construction inputs. Report supporting-document retrieval separately from sentence-level evidence and answer accuracy.

HotpotQA does not provide relation triples or a gold entity graph. Sentence-level support annotations are not relation-extraction labels. Exact page-title matching creates a simple entity-link graph, but this is not a modern learned representation and does not establish H1. The retrieval pilot does not generate answer text and does not test all six FAUSTUS path shapes, ambiguity handling, KODIAK semantics, or agenda acceptance. It is a useful external task for asking whether marker propagation helps evidence routing over real text-derived contexts; it cannot establish broad language understanding or H2.

## Alternatives considered

- **CLUTRR:** retained as a task-design reference but not adopted. Its official repository declares CC BY-NC 4.0 and the provenance/redistribution terms for linked templates and generated artifacts were unresolved in [the existing audit](R1_DATASET_CANDIDATE_AUDIT.md).
- **bAbI:** the Hugging Face `facebook/babi_qa` dataset card reports CC BY 3.0; the original Weston et al. paper and generator describe simulated, templated toy tasks. Useful as an external synthetic diagnostic, but not a real-text corpus. Primary paper: Weston et al. (2015), arXiv:1502.05698, [paper](https://arxiv.org/abs/1502.05698); [dataset card](https://huggingface.co/datasets/facebook/babi_qa).
- **ProofWriter / RuleTaker:** structurally attractive because it contains natural-language facts/rules, proof labels, and depth-controlled reasoning. Tafjord et al. describe the core theories as synthetic logic programs rendered with language patterns; Birds-Electricity adds small hand-written real-world theories and ParaRules paraphrases. The [official RuleTaker GitHub repository](https://github.com/allenai/ruletaker) licenses its code under Apache 2.0, but the inspected official data page did not expose a separate dataset license. Do not infer data rights from the code license; keep this candidate unadopted pending explicit data terms. Primary source: Tafjord et al. (2021), DOI [10.18653/v1/2021.findings-acl.317](https://doi.org/10.18653/v1/2021.findings-acl.317), [paper](https://aclanthology.org/2021.findings-acl.317/).

## Reproduction notes

Official landing page and downloads: <https://hotpotqa.github.io/>. The original repository describes the available files and schema at <https://github.com/hotpotqa/hotpot>. Do not mirror source data in this repository. The experiment plan is [R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md](R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md).
