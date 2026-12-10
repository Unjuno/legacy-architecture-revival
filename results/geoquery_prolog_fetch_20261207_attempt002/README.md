# R99 official GeoQuery Prolog fetch attempt 002

**Outcome: `NOT_RUN` for the corpus audit; official transport preflight failed again.** On 2026-12-07, the frozen UT Austin FTP request for `geoqueries880` returned `Connection refused` before receiving any bytes. The retrieval utility stopped at the first failed resource, so `geobase` and `geoquery` were not requested. No payload, corpus row, model, training result, or score was created.

This is a repeated transport observation, not evidence about the corpus contents, task suitability, or permanent source availability. No mirror or separately distributed XML was substituted. Retry only if the official endpoint becomes reachable or an authoritative UT Austin page publishes another route.

## Reproduction

```bash
python scripts/fetch_r99_official_geoquery.py \
  --output-dir /tmp/r99_official_geoquery_attemptNNN
```

The script is pinned to the exact FTP host and records partial failure. The attempt directory preserves the exact response manifest, environment details, script snapshot, and pre-fetch manifest. All tracked files are metadata/code only; no dataset payload is present.

H1/H2/H3 and historical-cause claims remain `NOT_RUN`. The overall research objective remains **ACTIVE**.
