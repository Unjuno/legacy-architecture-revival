# R99 data access manifest 001: official GeoQuery Prolog preflight

Registered: 2026-12-07 before payload access. Status: **AUTHORIZED PROLOG-ONLY FEASIBILITY AUDIT; NO MODEL TRAINING OR CONFIRMATION SCORING.** The user-authorized research goal allows use of openly licensed data. The official UT Austin page states GPL 2.0 for the listed Prolog files. This manifest limits the access to those files and scopes this operation to task-format/coverage/executor feasibility.

## H / T / D / C / U

- **H:** The official `geoqueries880` Prolog corpus, with its accompanying `geobase` and `geoquery` interpreter, contains enough supported logical-form and semantic diversity to justify a future H1/H2/H3 protocol using executable denotation evaluation.
- **T:** Fetch exactly these three files from the official UT Austin FTP links listed below. Record bytes and SHA-256. Inspect only the source data needed to inventory record counts, syntax/operators, exact/normalized duplicates, canonical AST families, and interpreter compatibility. Do not fetch `geoqueries250`, WASP XML, WASP code/data, or NQG split files. Do not train, tune, score candidate models, or access any separate confirmation split.
- **D:** The feasibility audit advances only if all three responses come from the pinned official host/path, hashes are recorded, the corpus parses without silently dropped rows, and an independent evaluator can match the official interpreter on every gold query within the supported subset. If the transport fails, preserve the failure and do not silently substitute a mirror. If syntax coverage or split-cluster counts are inadequate, record `NOT_READY` and redesign before any model run.
- **C:** GPL 2.0 is stated by the official data page, but this manifest is not a legal opinion. It authorizes local research inspection under the user's goal; it does not authorize publication of raw rows, predictions, or model artifacts. A separate artifact-distribution review is required before adding any derived row-level content to Git.
- **U:** No expected hash is available before download. Exact format, syntax coverage, duplicates, source/template clusters, corpus quality, executable compatibility, and feasibility of a 60/20/20 grouped split are unknown. H1/H2/H3 remain `NOT_RUN`.

## Exact resources

Source terms page: <https://www.cs.utexas.edu/~ml/nldata/geoquery.html>, observed SHA-256 `ea81ac29433bf7088ff2a8e90a1dfe387b2d6f6eed4c8301753a6338db8ee991` (2,191 bytes). The page links each named file directly and states GPL 2.0.

| File | Official source URL | Use in this preflight |
|---|---|---|
| `geoqueries880` | `ftp://ftp.cs.utexas.edu/pub/mooney/nl-ilp-data/geosystem/geoqueries880` | Questions, gold Prolog queries, syntax/coverage inventory |
| `geobase` | `ftp://ftp.cs.utexas.edu/pub/mooney/nl-ilp-data/geosystem/geobase` | Official database facts for query execution |
| `geoquery` | `ftp://ftp.cs.utexas.edu/pub/mooney/nl-ilp-data/geosystem/geoquery` | Official query-system semantics/runtime compatibility reference |

The retrieval implementation is [scripts/fetch_r99_official_geoquery.py](../scripts/fetch_r99_official_geoquery.py). Store the downloaded bytes in a local temporary directory, outside tracked Git paths. Preserve only the source URLs, retrieval metadata, hashes, aggregate inventory, code, and non-row-specific audit reports in the repository. If future distribution of data-derived artifacts is proposed, review the exact GPL 2.0 obligations first.
