# R22 candidate audit: FewRel 1.0 for HDC/VSA

Reviewed 2026-12-05. Status: **LEXICAL HDC CANDIDATE SCREENED: train-only feasibility FAIL; public validation NOT_RUN.**

## Primary provenance and permitted data

- Han et al. (2018), “FewRel: A Large-Scale Supervised Few-Shot Relation Classification Dataset with State-of-the-Art Evaluation,” EMNLP 2018, pp. 4803–4809, DOI [10.18653/v1/D18-1514](https://doi.org/10.18653/v1/D18-1514), [ACL Anthology](https://aclanthology.org/D18-1514/). The paper presents a few-shot relation-classification benchmark and describes corpus construction and human annotation.
- The [author-maintained FewRel 1.0 page](https://thunlp.github.io/1/fewrel1.html) states that the dataset contains 70,000 annotated sentences and is distributed under CC BY-SA 4.0. It links train and validation JSON, and says the test data are withheld for a competition. Attribute Han et al. and the dataset URL; identify modifications; distribute only under compatible CC BY-SA terms. The paper's own license and the GitHub repository's MIT software license do not replace the dataset license.
- The [author-maintained repository](https://github.com/thunlp/FewRel) has pinned master commit `278a2315d2138810a379cd8d5718914dc56e2582` (2022-05-04). At that commit, Git tree metadata reports `data/train_wiki.json` (14,298,985 bytes; Git blob `4fee283724b455bab1fcbf76bfdef02283bb44f5`) and `data/val_wiki.json` (3,534,147 bytes; blob `fe103ba5f52de1f0c070d66c7a8ba9de20c9f96c`). At audit time only metadata was read; after the protocol/runner/verifier commit, the pinned train JSON was downloaded and used for the train-only screen below. The validation JSON remains unaccessed. The `readme.md` at the pinned commit says FewRel 1.0 has 64 train relations and 16 validation relations; a hidden test has 20 relations, which the authors did not release. It recommends `train_wiki` and `val_wiki` for those splits.
- FewRel is sourced from Wikipedia/Wikidata and has long been public. MiniLM pretraining overlap or memorization cannot be ruled out. No official hidden test will be accessed. This candidate can support a bounded public-validation screen, not uncontaminated generalization or final benchmark claims.

## Candidate task and hypothesis boundary

FewRel's original purpose is few-shot extraction of a relation between two marked entities from sentence context, with episodes formed from relation classes and support/query examples. The relevant mechanism is HDC/VSA binding and bundling/class prototypes, not FAUSTUS marker propagation. This candidate is a representation and class-memory study; it must not be presented as a revival of the FAUSTUS inference mechanism.

- **A (HDC lexical):** deterministic character/word n-gram feature hashing into bipolar vectors, bundle labeled support examples per episode, classify queries by cosine similarity. Freeze encoding, dimension, tie rule and prototype procedure before opening examples.
- **B (HDC contextual, H1):** pinned frozen MiniLM sentence encoder, deterministic projection to the same HDC dimension, then exactly the same bundle/cosine HDC mechanism. H1 is B vs A on identical few-shot episodes and query labels; only representation changes.
- **C (lightweight comparator, H3):** same frozen MiniLM sentence features with normalized class centroids/cosine nearest prototype in continuous space. It uses no learned attention at its classifier stage, but B and C both require MiniLM attention at runtime; no H2 or attention-free deployment claim is possible.
- **D / F / G:** optional high-capacity teacher, lexical linear model and trained small MLP, only if feasibility shows they can be fairly trained on CPU within budget. Their absence will not be silently treated as H3 evidence. O is per-query gold ceiling, diagnostic only.

The repository goal's 1 pp / 2x efficiency thresholds are not suitable as defaults for 5-way/1-shot public-validation episodes without establishing task variance and baseline adequacy. Before any validation result is examined, freeze an adequacy floor and effect threshold from a separate train-only pilot. Report accuracy, macro-F1 across episode classes, calibration/tie rate, batch-1 latency, throughput, serialized representation size, process peak RSS and full-path cost (tokenization + MiniLM + projection + encoding + prototype/query). Separate one-time encoder/projection costs and offline preparation. Compare paired episodes, bootstrap by relation class and episode seed, and mark public validation as development evidence. Do not compare head-only time to full MiniLM time.

## Preflight risks and requirements

1. Verify live downloaded bytes against the pinned Git blob IDs before parsing; archive SHA-256, byte counts and retrieval timestamp. The blob IDs above authenticate repository metadata only, not downloaded bytes.
2. Inspect schema only after protocol and runner/verifier are committed. Confirm entity marker/span extraction, relation-key split disjointness, per-class support, duplicate/cross-split normalized sentence overlap and class/episode generation. If loader assumptions fail, stop before scoring and amend the protocol additively.
3. Keep validation public and selection-only. The official hidden test is unavailable; never infer test performance from validation.
4. Report pretrained-model overlap as unresolved and do not claim clean generalization. Use a lexical A that is a real frozen HDC baseline, not a deliberately weak keyword rule.
5. H1, H2 and H3 remain separate. B vs A can test representation transfer with the HDC mechanism fixed. B vs C tests mechanism choice only if both are adequate and use identical embeddings, episodes and full paths. Neither can test H2 because the runtime input path invokes MiniLM.
6. If open-source embedding weights are not available locally and rights/compute prevent their retrieval, candidate can still screen lexical HDC but H1 is NOT_RUN. No paid API or external compute.

## Train-only outcome and decision

The pinned train blob verified before parsing. The registered 30-episode lexical HDC schema/mechanics screen scored 40.53% mean 5-way accuracy versus the frozen 50% continuation threshold; the independent verifier reproduced all inputs, episodes and predictions. The candidate is **FAIL_CANDIDATE_ADEQUACY**, and public validation was **NOT_RUN**. This rejects only the current lexical encoder/task pairing; contextual HDC, H1/H3 and the dataset remain unevaluated. Do not access validation with this exact candidate. A future variant needs an additive protocol version and fresh train-only evaluation. Overall research objective remains **ACTIVE**.
