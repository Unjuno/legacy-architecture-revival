# bAbI Task 15 generator-lineage source audit plan

Registered 2026-12-08 before any new upstream-history or release-document lookup. Scope is source metadata and version-control history only. Do not retrieve, inspect, or process any additional bAbI data member or example.

## H / T / D / C / U

- **H:** Public primary-source history or release records may identify a generator revision or an explicit regeneration rule for the English Task 15 archive member; if so, the mismatch with the already-inspected pinned `Deduction.lua` can be attributed to a documented source revision rather than inferred from train examples.
- **T:** Inspect the upstream `facebookarchive/bAbI-tasks` history for `lua/babi/tasks/Deduction.lua`, its release/tag metadata, repository README/license and source distribution documentation; inspect first-party bAbI task paper/release references for the v1.2 archive and generation provenance. Record exact URLs, commit/tag IDs, dates, relevant file paths/sections, content hashes where retrieved, and whether any source states the archive-generation relationship. No archive or task data payload is in scope. Any new source file, if needed, must be limited to code/docs and must not include datasets.
- **D:** `DOCUMENTED_LINEAGE_FOUND` only if a first-party record explicitly binds the v1.2 English Task 15 member to a generator commit/version or explains its generation semantics. `DOCUMENTED_LINEAGE_NOT_FOUND` if the searched first-party history/docs contain no such binding. `INCONCLUSIVE_SOURCE_UNAVAILABLE` if primary records cannot be fetched or authenticated. Do not infer a specific historical cause from structural resemblance or mismatch alone.
- **C:** The mismatch may arise from a later unrecorded generator, task-specific data transformation, archive assembly, or a defect in the earlier parser/source interpretation; absent an explicit binding these remain unresolved alternatives.
- **U:** A lineage result does not establish architecture performance, H1/H2/H3, test-split validity, semantic correctness beyond existing train-only internal consistency, or historical failure cause. No model or benchmark is run.

## Frozen boundaries

- Existing train-only records remain immutable and are not reread or extended in this source-only audit.
- No test, 10k, Hindi, shuffled, or other data variant is opened.
- Preserve exact source URLs, retrieval dates, hashes, and quoted section identifiers; distinguish first-party claims from later mirrors and from our inference.
- Overall research objective remains ACTIVE / NOT COMPLETE regardless of this audit's result.
