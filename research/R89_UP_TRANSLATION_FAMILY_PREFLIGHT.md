# R89 amendment 003: Tatoeba translation-family metadata preflight

Date: 2026-12-07. **Preregistered metadata-only feasibility audit.** This does not authorize role-label profiling, split assignment, model fitting, or evaluation.

## H, T, D, C, U

**H:** The official Tatoeba sentence endpoint exposes enough stable related-sentence identifiers to construct an auditable translation-family graph for the 371 provenance-verified UP rows. This is a metadata availability hypothesis, not a claim that such a graph proves split independence.

**T:** Use only the 371 `(text_sha256, Tatoeba ID)` mappings in [attempt 002 adjudication](../results/up_gold_sentence_provenance_preflight_20261207_attempt002/README.md). Pin the official OpenAPI description by URL and SHA-256. For each ID, request `GET /unstable/sentences/{id}`. Retain only request status, returned sentence ID, language, approval/license/owner fields, and IDs in the documented related/translation fields. Discard sentence text and all fields outside that allowlist before writing any artifact. Do not request audio, comments, tags, or role labels. Build an undirected graph only from documented direct translation relationships among the 371 included source IDs; compute connected components deterministically. Do not infer links from sentence text, users, or semantic similarity. The seven unresolved corpus rows remain excluded.

**D:** `PASS_METADATA_FEASIBILITY` only if all 371 requests return an unambiguous record for the requested ID, the OpenAPI documentation defines related/translation identifiers, returned relation structures are complete and untruncated under the documented endpoint, and the allowlisted output passes an independent schema/hash audit with zero raw text or extra fields. Otherwise `FAIL_OR_UNCERTAIN` and do not create a split. Report component count and size distribution descriptively. Passing this gate does not establish source-family completeness, an independent split, annotation quality, or task adequacy; each requires separate review and preregistration.

**C:** API endpoint instability or deletions may make current records differ from the source snapshot; translation relations may not be symmetric, exhaustive, or historically stable; indirect translation paths may be omitted; restricting edges to included corpus IDs can miss external bridges; shared templates or duplicate annotations may leak across components despite distinct sentence IDs.

**U:** The API documentation says the per-sentence endpoint returns text and metadata about related sentences. The current corpus file has no source IDs. Attempt 002 resolves 371 rows to unique IDs, but has not queried relation metadata. No label data, model, or split will be accessed by this preflight.

## Stop boundary and next decision

This audit can only establish whether a provenance-linked grouping input is available. After it, audit the UP Gold annotation protocol and label schema without opening an evaluation split; then preregister a rights-filtered fit/development partition, parser and baseline-adequacy gates. If relation metadata is incomplete or the candidate cannot support a defensible split and baseline, park R89 and resume a fresh FAUSTUS-style task design. H1, H2, and H3 remain `NOT_RUN` until those gates pass.
