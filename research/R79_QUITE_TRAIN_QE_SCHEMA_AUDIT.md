# R79 QUITE train-only evidence/query schema audit

Status: **REGISTERED TRAIN-ONLY SCHEMA AUDIT; NO MODEL FIT OR PREDICTION.** This follows R78's PASS for numeric premise/ProbLog structure. It checks whether the fit-group evidence/query (QE) inputs have a usable natural-language schema and align with the official target blocks before any development scoring protocol is frozen.

## Access boundary

Only official-`train` JSON and QE ProbLog blocks from the R56 fit allowlist (ALARM, ASIA, CHILD, INSURANCE, MUNIN) may be fetched. Do not request HAILFINDER, official validation/test, WEP, additional silver QE, or reserved DIABETES/HEPAR2. No input values, labels, answers, text, variable names, or per-example identifiers may be written. The runner emits aggregate field names, types, counts, source hashes, and environment only.

## H/T/D/C/U

- **H:** The fit-group QE payloads expose explicit query/evidence fields that align by count with the official ProbLog QE target blocks, making a future text-to-query/execution study technically specifiable.
- **T:** From pinned official metadata, select only official-train files for the five fit groups. Inspect `evidence_query_pairs` schema and aggregate the presence/types of `query` and `evidences`, count blocks per subnetwork, and verify counts against the aligned official QE ProbLog blocks. Do not read or emit values of `answer`, `id`, `reasoning_types`, text, or target statements.
- **D:** Advance to a distinct H1/H2 protocol only if the five groups are selected, every subnetwork's QE count exactly aligns with its ProbLog block count, at least 100 QE records are present, and at least 95% have a nonempty query plus nonempty evidence representation that can be read as text or as structured fields. Otherwise record `FAIL_SCHEMA_FEASIBILITY` and redesign/park before accessing HAILFINDER.
- **C:** Schema/field presence does not show that query/evidence language maps unambiguously to the ProbLog representation or that a parser can generalize to held-out Bayesian networks.
- **U:** Five fit networks only; text may require context-sensitive state/entity linking; later source-network test coverage is small; no semantics, quality, runtime, H1/H2/H3, or historical-cause evidence.

## Provenance and next step

QUITE primary source: Schrader et al. (2024), EMNLP 2024, DOI `10.18653/v1/2024.emnlp-main.153`, arXiv `2410.10449`, §§3.1, 3.3.2, 4.2. The source describes evidence observations, single-variable queries, and a separate ProbLog parsing stage. Dataset license and source-group limitations are summarized in [R50](R50_QUITE_CANDIDATE_AUDIT.md); fit split and undefined-posterior handling are in [R56](R56_QUITE_SENTINEL_AWARE_GROUP_FEASIBILITY.md). R78 is a train-only numeric-premise schema pass, not an experiment result.

If this audit passes, freeze a premise-parser development screen using only the previously registered fit groups and then the already designated HAILFINDER development group. Treat QE parsing as a separate component. Do not request confirmation data until the development gates, exact end-to-end routes, and independent replay are committed.
