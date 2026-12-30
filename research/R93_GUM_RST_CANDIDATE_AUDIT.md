# R93 GUM RST/eRST discourse-graph candidate audit

Date: 2026-12-07. Status: **PRIMARY-PAPER AND OFFICIAL-REPOSITORY LICENSE/SPLIT AUDIT; NO TEXT OR ANNOTATION PAYLOAD ACCESSED. ORIGINAL CONDITIONAL ADVANCE IS SUPERSEDED BY [AMENDMENT 001](R93_GUM_FEASIBILITY_AMENDMENT_001.md): CANDIDATE PARKED BEFORE PAYLOAD ACCESS.**

## Candidate and source record

The Georgetown University Multilayer Corpus (GUM) is an English multi-genre corpus with human-annotated discourse structures. The official `amir-zeldes/gum` repository was pinned at commit `1d999e5a0327ecb83015007774f6a9be23ecbc41` (release V12.2.0, commit dated 2026-11-10). Its README lists train/dev/test and out-of-domain `test2` partitions and identifies RST/eRST files (`rst/rstweb`, dependency-converted `.rsd`, and DISRPT relation files). The official `splits.md` lists document IDs for every partition. This audit read those split names only; no example content was opened.

Relevant primary research:

- Zeldes (2017), “The GUM Corpus: Creating Multilayer Resources in the Classroom,” *Language Resources and Evaluation* 51(3), 581–612, DOI [10.1007/s10579-016-9343-x](https://doi.org/10.1007/s10579-016-9343-x).
- Liu and Zeldes (2023), “Why Can’t Discourse Parsing Generalize? A Thorough Investigation of the Impact of Data Diversity,” arXiv [2302.06488v1](https://arxiv.org/abs/2302.06488). The paper describes GUM as human-annotated, reports a multi-genre document split, and demonstrates substantial cross-genre generalization risks for neural parsers.
- Zeldes et al. (2025), “eRST: A Signaled Graph Theory of Discourse Relations and Organization,” *Computational Linguistics* 51(1), 23–72, DOI [10.1162/coli_a_00538](https://doi.org/10.1162/coli_a_00538). The official corpus README recommends this citation for discourse-relation and signal annotations.

## Rights and split audit

The official [`LICENSE.md`](https://github.com/amir-zeldes/gum/blob/1d999e5a0327ecb83015007774f6a9be23ecbc41/LICENSE.md) explicitly distinguishes annotation rights from source-text rights: all annotations are CC BY 4.0; each text follows its underlying license. The same document groups source licenses by genre: Academic sources are CC BY 4.0; Court sources are CC BY 4.0 with individual source metadata; essays, fiction, letters, podcasts and how-to texts include CC BY-NC-SA material; biographies and travel texts include CC BY-SA; Wikinews/interviews are CC BY 2.5; Reddit is noncommercial-only and subject to Reddit terms. This makes a restricted subset potentially usable, but the repository-level `other/NOASSERTION` metadata is not itself the grant.

Only document-level rows whose source metadata confirms a compatible CC BY license should be considered for data access or redistribution. A future study must exclude source rows without a clear individual source/license record, and must preserve attribution, license references and modifications. In particular, do not assume all `academic` or `court` documents share identical terms without checking their per-document metadata. Train/dev/test/test2 are document-ID partitions, but no independent split replay, document source audit, or content overlap scan was run here.

## H / T / D / C / U

- **H (candidate):** Modern text representations may help construct RST/eRST discourse structures that can then be queried by a lightweight graph executor. The dataset can test semantic-structure acquisition on human annotations and document-level genre holdouts.
- **T (completed):** Read the official corpus README, `LICENSE.md`, and `splits.md` at the pinned release, plus the GUM cross-genre parsing paper. No text, annotation instance, test file, or model artifact was accessed. Details are in the [R93 archive](../results/gum_rst_candidate_audit_20261207_r1/README.md).
- **D:** `CONDITIONAL_ADVANCE_TO_TASK_PROTOCOL_DESIGN`. Proceed only with (1) a document-level license manifest restricted to explicitly CC BY sources; (2) a fixed RST/eRST task whose graph labels and inference queries have a principled, independently implemented semantics; (3) a competent-parser adequacy gate; and (4) a fresh split plan respecting source/document lineage. Do not access test/test2 payloads before these gates are frozen.
- **C:** RST/eRST structures are discourse relations, not FAUSTUS link labels or knowledge graphs. A tree/path is not necessarily a valid entailment chain. Annotation is human-originated but may not provide independent adjudication/agreement for every current version. Multi-genre corpora contain style variation and limited document counts per genre; held-out document IDs do not guarantee external source independence.
- **U:** No text or annotations, exact license-filtered counts, parser scores, model outputs, benchmark costs, H1/H2/H3 or historical-cause results exist. This audit does not establish that marker passing is appropriate for RST or that the data pass a source-disjointness gate.

## Decision and next milestone

This is a promising rights-manifest candidate and a possible semantic-structure stress test, not yet a FAUSTUS benchmark. Next milestone: inspect only official document metadata needed to build a source/license manifest, without opening text-bearing files. If enough compatible documents remain and the RST graph supports an explicit query with a sound formal oracle, write and commit a separate preregistration before retrieving or scoring any examples. If the task reduces to ordinary constituency parsing or lacks a valid reasoning target, park it and retain the source audit.

## Sources

- Official corpus: [GitHub repository](https://github.com/amir-zeldes/gum/tree/1d999e5a0327ecb83015007774f6a9be23ecbc41), particularly `README.md`, `LICENSE.md`, and `splits.md`.
- Liu & Zeldes (2023), [arXiv:2302.06488v1](https://arxiv.org/abs/2302.06488).
- Zeldes et al. (2025), [eRST ACL Anthology page](https://aclanthology.org/2025.cl-1.3/).
- Metadata-only record: [R93 archive](../results/gum_rst_candidate_audit_20261207_r1/README.md).
