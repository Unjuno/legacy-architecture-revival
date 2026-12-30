# R93 GUM metadata and task-feasibility amendment 001

Date: 2026-12-07. This is an additive follow-up to [`R93_GUM_RST_CANDIDATE_AUDIT.md`](R93_GUM_RST_CANDIDATE_AUDIT.md), based only on official `LICENSE.md` and `splits.md` at pinned GUM commit `1d999e5a0327ecb83015007774f6a9be23ecbc41`. No text, annotation instance, corpus file, or model output was accessed. This amendment supersedes R93's conditional advance decision with a candidate park.

## Reproducible metadata finding

The official split file lists 301 unique document IDs with no cross-split overlap: 211 train, 32 dev, 32 test, and 26 out-of-domain test2. The official license assigns Academic source documents to sources each declared CC BY 4.0; all other genre groups require separate source terms or include mixed/noncommercial licenses. Restricting the candidate to the explicitly listed Academic group yields only 18 documents:

| Split | Academic document IDs | Count |
|---|---|---:|
| Train | GUM_academic_art, census, economics, enjambment, epistemic, games, huh, implicature, lighting, mutation, replication, salinity, theropod, thrones | 14 |
| Dev | GUM_academic_exposure, librarians | 2 |
| Test | GUM_academic_discrimination, eegimaa | 2 |
| Test2 | none | 0 |

The file names above are document IDs only. Since no document text was fetched, these counts establish split allocation of the Academic genre, not individual source-lineage independence. The 2-document development and test partitions are inadequate for a credible multi-seed, genre-aware performance estimate. Expanding to other genres would require source-specific license verification; where that metadata is embedded only in annotation/text files, accessing it would cross the current no-payload boundary.

## Task-semantics gate

RST/eRST annotations encode discourse relations and organization. They do not establish that an edge is a logical premise, that a rhetorical path preserves truth, or that a path is a sound answer proof. A corpus study could evaluate discourse parsing or graph-structure acquisition, but the current candidate does not yet define a principled query oracle for FAUSTUS-style semantic inference. Recasting it as ordinary relation-label extraction would not test the intended reasoning mechanism.

## H / T / D / C / U

- **H:** A learned representation might acquire annotated RST/eRST structures for a fixed graph executor; this remains a broad candidate hypothesis, not a registered H1.
- **T:** Re-read only the official license and split metadata at the pinned commit; independently count split IDs, duplicates, and Academic IDs. The reproduction archive has exact hashes and IDs.
- **D:** `PARKED_INSUFFICIENT_LICENSED_SAMPLE_AND_NO_SOUND_INFERENCE_QUERY`. No payload access, benchmark generation, or experiment is authorized by this audit. Reopen only if a clearly licensed, sufficiently large document-level subset and a sound graph-query semantics are independently established.
- **C:** The corpus is multi-genre and human annotated, and may be useful for discourse parsing; this park does not reject RST parsing or marker execution generally.
- **U:** No individual source lineage, text overlap, annotation agreement, parser score, experiment, runtime, H1/H2/H3, or historical-cause result was measured.

## Sources and hashes

- Official [LICENSE.md](https://github.com/amir-zeldes/gum/blob/1d999e5a0327ecb83015007774f6a9be23ecbc41/LICENSE.md), SHA-256 `54ce03d1784ed081d6e829d811d41d3f25e35041df1afec14417590b18a70257`.
- Official [splits.md](https://github.com/amir-zeldes/gum/blob/1d999e5a0327ecb83015007774f6a9be23ecbc41/splits.md), SHA-256 `7a1b51ab332ae84d9693824ef067ec1dbfad4275111608231eb5e409437ea6d7`.
- Detailed candidate audit: [`R93_GUM_RST_CANDIDATE_AUDIT.md`](R93_GUM_RST_CANDIDATE_AUDIT.md); count archive: [`R93 result`](../results/gum_rst_feasibility_audit_20261207_r1/README.md).
