# R99 official GeoQuery Prolog fetch attempt 001

**Outcome: `NOT_RUN` for the corpus audit; transport preflight `FAIL`.** On 2026-12-07 the frozen official FTP request for `geoqueries880` was refused before any bytes arrived. No corpus file, training, or scoring was produced. The accompanying same-owner HTTPS checks returned 404 for the three file names, while the official FTP HTTPS endpoint returned 503. No mirror or separate WASP/NQG resource was substituted.

This archive preserves the exact source manifest, frozen retrieval utility and data-access manifest, and environment/endpoint observations. The failed response is not evidence about dataset contents, task suitability, or model performance. The script stops at the first failed file; `geobase` and `geoquery` were not attempted after that refusal. Retry only if the official endpoint becomes available or the authoritative host publishes another route. Do not infer that this candidate is permanently unavailable.

## Reproduction

From the repository root, run:

```bash
python scripts/fetch_r99_official_geoquery.py --output-dir /tmp/r99_official_geoquery_retry
```

The script is pinned to the official host/path by [manifest 001](../../../research/R99_DATA_ACCESS_MANIFEST_001.md), records partial failures, and does not use mirrors. The archived attempt was run under Python 3.12.14 on Linux x86_64; exact endpoint observations and UTC timestamp are in `environment.json` and `source_manifest.json`.

## Scope and interpretation

This only records transport feasibility. R99 task coverage, executable-query compatibility, split adequacy, H1/H2/H3 and historical-cause hypotheses are all `NOT_RUN`. R75's pending human semantic review and R101's missing task/teacher prerequisites remain independent workstreams. Overall research objective remains **ACTIVE**.

All files in this archive are metadata, code snapshots, or source notices; no data payload is included.
