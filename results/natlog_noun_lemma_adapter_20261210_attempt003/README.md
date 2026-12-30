# Static noun lemma adapter attempt003

Date: 2026-12-10. Status: **PASS_NOUN_LEMMA_ADAPTER_MECHANICS**.

This replay passed the exact surface/unique lemma fallback, noun-only WordNet provider spy, parser-version, OOV-query-boundary and repeated target rejection checks on authored sentences. It does not use WHiC rows, WordNet DB files, MiniLM weights or trained heads. The later attempt004 adds explicit character-span checks for MiniLM pooling. Exact output is in `raw_output.json` and checksummed in `SHA256SUMS`.
