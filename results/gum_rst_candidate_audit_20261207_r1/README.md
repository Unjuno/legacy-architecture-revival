# R93 GUM RST/eRST candidate audit r1

Date: 2026-12-07. **Primary-paper and official repository metadata audit only; no corpus text or annotation payload accessed. Conditional advance to protocol design.**

## Finding

The official `amir-zeldes/gum` repository was pinned at `1d999e5a0327ecb83015007774f6a9be23ecbc41` (V12.2.0). Its README identifies RST/eRST representations and train/dev/test/test2 document splits. `splits.md` lists document IDs. The repository API's license field is `other`/`NOASSERTION`; the official `LICENSE.md` is the relevant source: all annotations are CC BY 4.0, while each underlying text retains source-specific terms. It lists mixed licenses by genre, including CC BY 4.0, CC BY-SA, CC BY-NC-SA and Reddit noncommercial terms. Genre-level labels are leads only; each candidate document needs its own source/license evidence.

The research literature identifies GUM as human-annotated and documents multi-genre parsing generalization risks. However, RST/eRST rhetorical links are not automatically logical entailment edges, and held-out document IDs do not prove source lineage independence. A useful experiment must define a valid graph query, an independent semantic oracle, and a competent-parser ceiling/adequacy gate before any payload access.

## Decision and scope

`CONDITIONAL_ADVANCE_TO_TASK_PROTOCOL_DESIGN`. Before data access: build a document-level source/license/split manifest from non-text metadata; filter strictly to individually verified compatible CC BY sources; define a graph task with explicit sound semantics and independent oracle; freeze a source/document-lineage split and parser adequacy gate. If the permitted subset is too small or no meaningful reasoning query is justified, park GUM and preserve this audit.

No text, annotation instance, test/test2 file, or model artifact was opened. No rights manifest, split replay, task, parser, prediction, runtime or model was produced. H1, H2, H3 and historical-cause claims are `NOT_RUN`. This is a candidate screen only.

## Reproduction record

Official repository inspected at the pinned commit:

- `README.md`: release version, RST/eRST file families and split names.
- `LICENSE.md`: annotation/text distinction and genre-level source license notes.
- `splits.md`: document IDs by partition; IDs only, no corpus payload.
- Repository metadata API: reports `other`/`NOASSERTION`; not treated as a text license grant.

Primary sources and exact versions are recorded in [the research audit](../../research/R93_GUM_RST_CANDIDATE_AUDIT.md). No corpus release archive was downloaded.

## H / T / D / C / U

- **H:** Modern learned representations might acquire discourse structure for a lightweight graph executor; candidate only, not a registered H1.
- **T:** Read the pinned official README/license/splits metadata and cited primary research; no payload.
- **D:** Conditional protocol-design advance, subject to the four gates above. No experimental pass/fail.
- **C:** RST/eRST is not FAUSTUS semantics; graph paths may not be sound inference; human annotation does not imply independent adjudication; genres and sources can be correlated.
- **U:** Exact eligible document count, rights lineage, annotation quality for this release, task feasibility and all performance/cost quantities are unknown.

## Sources

- Zeldes (2017), DOI [10.1007/s10579-016-9343-x](https://doi.org/10.1007/s10579-016-9343-x).
- Liu & Zeldes (2023), [arXiv:2302.06488v1](https://arxiv.org/abs/2302.06488).
- Zeldes et al. (2025), DOI [10.1162/coli_a_00538](https://doi.org/10.1162/coli_a_00538), [ACL Anthology](https://aclanthology.org/2025.cl-1.3/).
- Official repository pinned at [commit `1d999e5a0327ecb83015007774f6a9be23ecbc41`](https://github.com/amir-zeldes/gum/tree/1d999e5a0327ecb83015007774f6a9be23ecbc41).
