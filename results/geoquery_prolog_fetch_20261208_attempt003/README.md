# R99 official GeoQuery Prolog fetch attempt 003

**Outcome: `NOT_RUN` for the corpus audit; official endpoint remains unreachable.** On 2026-12-08 03:50 UTC, the preregistered exact UT Austin FTP URL for `geoqueries880` returned `URLError: [Errno 111] Connection refused` before any bytes arrived (`partial_bytes: 0`). The frozen fetcher stopped at that first resource, so `geobase` and `geoquery` were not requested. No corpus payload, row, model, training output, or score exists in this archive.

This is a third transport observation only. It does not establish corpus content, quality, task suitability, permanent unavailability, or a historical performance cause. No mirror or separate WASP XML was substituted. The R99 payload audit remains `NOT_RUN`; resume only after the official endpoint or another authoritative official route is shown to be available.

## Reproduction

The frozen command was:

```sh
python scripts/fetch_r99_official_geoquery.py \
  --output-dir /tmp/r99_official_geoquery_attempt003
```

The only retained response is the metadata-only [`source_manifest.json`](source_manifest.json). No third-party dataset bytes are committed. SHA-256 values are listed in [`SHA256SUMS`](SHA256SUMS).
