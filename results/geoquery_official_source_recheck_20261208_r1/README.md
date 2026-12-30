# R99 official GeoQuery source-page recheck

**Outcome: `SOURCE_PAGE_UNCHANGED; CORPUS_FETCH_NOT_RUN`.** On 2026-12-08 07:43 UTC, the official UT Austin GeoQuery metadata page returned HTTP 200 over HTTPS. Its 2,191-byte body has the same SHA-256 as the source-page observation recorded in the R99 access manifest (`ea81ac29433bf7088ff2a8e90a1dfe387b2d6f6eed4c8301753a6338db8ee991`). It still lists the same official FTP paths for `geobase`, `geoqueries880`, `geoqueries250`, and `geoquery`, and still contains the GPL 2.0 notice.

This metadata check found no changed or replacement download route. No FTP endpoint was contacted; no corpus payload, row, query, label, or model was accessed. The previous exact-URL fetch failures therefore remain the latest transport evidence. Do not repeat the corpus fetch until an authoritative route change is observed.

## Reproduction

```sh
python scripts/check_r99_official_page_metadata.py \
  --output /tmp/geoquery_source_recheck.json
```

The script follows only the official HTTPS metadata page and records its response metadata, hash, GPL notice marker, and linked FTP URLs. It does not follow dataset links. The observed report is [`source_manifest.json`](source_manifest.json).
