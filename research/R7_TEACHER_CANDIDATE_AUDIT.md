# R7 offline relation-extraction teacher candidate audit

Reviewed: 2026-12-04. Status: **FLAN-T5 and REBEL candidate gates failed; confirmatory H1 NOT_RUN**.

## Rejected first candidate: FLAN-T5-small prompt

The pinned `google/flan-t5-small` candidate is Apache-2.0, but the frozen R7 JSON prompt generated 0 valid structured outputs across 20 validation fact sentences (three examples). Several alternate formats and a small number of FLAN-T5-base prompts were also incomplete or inconsistent. This disqualifies that candidate/prompt only; the 1,000-example test partition was never sent to either checkpoint. Details and raw output are in [the preserved R7 archive](../results/r7_synthetic_extraction_h1_20261204_r1/README.md).

## REBEL candidate

- Candidate: `Babelscape/rebel-large`, pinned Hub revision `44eb6cb4585df284ce6c4d6a7013f83fe473c052` ([model card](https://huggingface.co/Babelscape/rebel-large/tree/44eb6cb4585df284ce6c4d6a7013f83fe473c052)).
- The official model card calls this a sequence-to-sequence relation extractor for 200+ Wikidata relation types and documents special-token output: `<triplet> head <subj> tail <obj> relation`. It cites Huguet Cabot & Navigli (2021), “REBEL: Relation Extraction By End-to-end Language generation,” Findings of EMNLP 2021, DOI [10.18653/v1/2021.findings-emnlp.204](https://doi.org/10.18653/v1/2021.findings-emnlp.204), [ACL Anthology](https://aclanthology.org/2021.findings-emnlp.204/), [arXiv:2106.09213](https://arxiv.org/abs/2106.09213).
- The pinned model card declares **CC BY-NC-SA 4.0**, not Apache. This permits noncommercial research subject to attribution/share-alike terms but makes the checkpoint unsuitable for assuming unrestricted commercial deployment. Treat outputs/artifacts conservatively and do not redistribute weights. A later deployment-oriented claim needs a checkpoint with appropriate commercial terms.
- Metadata: BART architecture, `d_model=1024`, vocabulary size 50,272; `model.safetensors` advertises 1,625,455,696 bytes. The current executor has 5 visible CPUs, about 17 GiB RAM and sufficient disk. A 20-sentence CPU output-format smoke took 31.49 s (0.635 sentences/s), peak RSS 1,993,756,672 bytes, one thread; raw predictions/environment are archived in `rebel_validation_probe.json`. At about seven fact sentences/example, a naive linear projection is roughly 3.1 hours for the 1,000-example test; this is an estimate, not a measured full-run duration.
- The model card links the training corpus to Babelscape's REBEL dataset and Wikipedia-derived relation extraction. The current R7 task uses newly generated nonce entities and sentences, so exact example memorization is not possible. Familiarity with the relation ontology and sentence patterns remains a possible source of advantage; this is synthetic mechanism evidence only.
- Validation-only outputs from a handful of generated sentences include plausible mappings: `child` and `father` for `parent_of`, `capital of` and `capital` (with opposite head/tail direction) for `capital_of`, `employer` for `works_for`, and `located in the administrative territorial entity` for `located_in`. REBEL also emitted an extra incorrect `located_in` relation on one capital sentence. These outputs show a parseable interface, not adequate precision/recall. Freeze the mapping, deduplication, direction normalization and unsupported-label policy before evaluating any larger validation sample.

### REBEL R7b validation decision

The frozen [R7b protocol](R7B_REBEL_EXTRACTION_H1_PLAN.md) was evaluated on a fresh 200-example validation set (1,377 fact sentences). Parse validity was 1.000, but mapped-triple precision 0.7957 and recall 0.8627 missed the predeclared 0.90 gates. Exact graph match was 0.05; the fixed marker executor answered 0.680 versus 1.000 for the train-template cue parser and gold-graph oracle. Inference took 2,163.36 s and peak RSS was 1,972,105,216 bytes on one CPU thread. The independent archive verifier passes. Per preregistration the test split was not scored and confirmatory H1 is NOT_RUN. This rejects this checkpoint/mapping for this protocol only; it does not establish a general limit of RE or marker passing. See [the full result archive](../results/r7b_rebel_h1_20261204_r1/README.md).

## ReLiK alternative

The official [`relik-ie/relik-relation-extraction-small` pipeline card](https://huggingface.co/relik-ie/relik-relation-extraction-small/tree/5ec49fa288ac5855a9d632c16e724e1568e2e1b1) at revision `5ec49fa288ac5855a9d632c16e724e1568e2e1b1` declares Apache-2.0, and primary paper Orlando et al. (2024), “Retrieve, Read and LinK,” arXiv:2408.00103, documents the reader/retriever design. Its config references `relik-ie/relik-reader-deberta-v3-small-re-wikipedia` and `relik-ie/encoder-e5-small-v2-wikipedia-relations`; the inspected child model cards do not state separate licenses. The pipeline config also depends on a relation index. Do not select or download those components until their provenance/license, index size, inference path and task relation coverage are established. An Apache-2.0 pipeline card alone does not settle the child checkpoint/data terms.

## Decision and next action

REBEL is disqualified under the frozen candidate gate; do not score its held-out test. Any further extraction study requires a distinct task/candidate with a fresh preregistration and verified rights. The existing test remains unscored. Overall goal remains active; H1, H2, H3 and historical-cause claims remain open.
