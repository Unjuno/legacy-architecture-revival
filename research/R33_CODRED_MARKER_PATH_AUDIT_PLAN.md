# R33 CodRED train-only marker-path candidate audit

Status: **COMPLETED: TRAIN-ONLY SCHEMA PASS; CANDIDATE PARKED FOR RESOURCE/SEMANTIC MISMATCH.** This is a candidate audit, not a model experiment and not a source-faithful FAUSTUS/KODIAK reproduction. See [R33 report](../results/codred_marker_path_audit_20261205_r1/README.md).

## Candidate and provenance

Candidate source: Yao et al. (2021), “CodRED: A Cross-Document Relation Extraction Dataset for Acquiring Knowledge in the Wild,” EMNLP 2021, pp. 4452–4472, DOI [10.18653/v1/2021.emnlp-main.366](https://doi.org/10.18653/v1/2021.emnlp-main.366). The paper's §§2–3 and Table 1 describe human-annotated relation facts and reasoning text paths, including adversarial hard negatives. §9 attributes text to Wikipedia (CC BY-SA 3.0/GFDL) and Wikidata (CC0). The author's code repository is [thunlp/CodRED](https://github.com/thunlp/CodRED), inspected at commit `033c9e9d72a6fd97493aa87948e9509fd0f83e1a`; its `LICENSE` is MIT for code and is not treated as a license for included Wikipedia-derived text.

The registered payload is only `baseline/data/rawdata/train_dataset.json`, 9,430,185 bytes, Git blob `3c52322a31255ae4bb344032b9600cf30545aa9d`. Data remain outside this repository. No raw text or copied records may be archived. Attribution and file-level rights stay attached to any future use.

The author README says `evidence_train.json`, `evidence_dev.json`, and `evidence_test.json` are not released in this repository. Thus the study cannot assume sentence-level evidence labels from those files. The official baseline source expects train rows of `[key, doc1, doc2, relation]`; the schema and the exact meaning of `doc1`/`doc2` must be independently checked on train before designing a model. The paper's open setting retrieves among 5,882,234 Wikipedia documents and averages 3,646 path candidates per pair. That full retrieval setting is out of scope for this preflight.

## Question and scope

Can the author's released train payload support a reproducible, compute-bounded **generic cross-document relation-path** study in which relation evidence is structured and traversed with marker passing? If so, is a later fixed-executor representation experiment possible without confusing this with Norvig's KODIAK semantics?

CodRED's Wikidata relation vocabulary is not Norvig's KODIAK primitive link inventory (Norvig 1989, Table 1, printed p. 595), and CodRED's cross-document paths are not Table 2/3 inference patterns. Any later experiment must be called a generic marker-passing adaptation. A KODIAK/FAUSTUS claim requires a separately source-justified ontology mapping and is not licensed by this candidate.

## H/T/D/C/U for this preflight

- **H:** The pinned train file contains enough explicit, unambiguous path/document/mention structure to define an aggregate-only train audit and possibly a later fixed-executor study, while preserving the distinction between annotated candidate paths and unrestricted document retrieval.
- **T:** Verify Git blob and byte count before parsing; independently parse only the train JSON; report row/fact/path counts, relation support, schema types, document-token/path lengths and malformed-field counts as aggregates. Save no document, entity surface, or source record. Recompute the aggregates with a separately implemented verifier.
- **D:** `PREFLIGHT_PASS` only if byte identity matches, both parsers agree on all aggregate counts, row schema is consistent, at least one path-bearing positive relation example is present, and no undeclared document retrieval step is needed to reconstruct the released candidate path. Otherwise `PARKED_SCHEMA_OR_SOURCE_MISMATCH` or `PREFLIGHT_UNCERTAIN` according to the observed issue.
- **C:** Repository fields may encode preprocessed candidate pairs rather than genuine multi-hop evidence; empty/`n/a` labels and adversarial negatives may have task-specific sampling. A schema pass does not show that marker passing is appropriate, or that the candidate distribution represents natural-world inference.
- **U:** This preflight does not measure model quality, H1/H2/H3, efficiency, annotation completeness, generalization, full FAUSTUS behavior, or historical failure causes. It reads no dev/test payload and does not authorize later split use.

## Access, execution, and stopping rules

1. Use the pinned train-only file from the registered author commit; verify byte count/Git blob before JSON decoding.
2. Do not open `dev_dataset.json`, any Codalab/hidden test, any evidence split, or the Wikipedia raw-document dumps in this audit.
3. Keep data and exact entity/document text out of the repository. Store aggregate JSON, input hashes, code and verifier only.
4. Freeze the preflight runner and independent verifier before parsing train. Use the lockfile and exact command recorded by the run.
5. If the released format contains no explicit evidence path, or if compiling it requires reconstructing evidence labels absent from the release, stop this candidate before fitting and document that limitation.
6. A pass only authorizes a *new* preregistration for a train-only H1 screen. No H1, H2, or H3 result is implied here. Any later H2 comparison must include runtime mention/link resolution and the entire retrieval/encoding/traversal path; a precompiled path-only executor is not end-to-end light deployment.

## Primary-source interpretation

Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13, 569–620, DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §2 separates parsing into a semantic network from subsequent marker propagation and identifies their lack of interaction as a serious issue. Tables 1–3 specify KODIAK primitives and inference patterns. This motivates a representation/executor boundary, but does not establish that CodRED relations instantiate those primitives.

## Result

The registered train preflight and independent replay passed source identity and aggregate schema checks. The candidate is nevertheless parked: the four-field dataset points to external documents, the published evidence-label files are not released, and reconstructing the authors' path requires large external dumps (about 68.8 GB by HTTP HEAD), above the free local disk observed in this cycle. The relation vocabulary also does not map to KODIAK's primitive semantic links. No model or evaluation split was accessed. The overall research goal remains active; choose a fresh task with accessible evidence and source-matched semantics.
