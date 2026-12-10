# WordNet lookup resource preflight amendment002

Date: 2026-12-10. Filed after attempt001 failed before completing any query. The official database-only archive has nine files and no lexnames. NLTK 3.9.2 WordNetCorpusReader requires lexnames and exits with OSError during construction. The exact error and runner are preserved in [attempt001](../results/natlog_wordnet_lookup_resource_preflight_20261210_attempt001/README.md). No extra WordNet code/support archive will be fetched.

## Amended reader

- Keep the same official DB-only archive, exact hash, local extraction, license terms, ten frozen probe pairs, 1,000 repeats, timing boundaries, and fail policy.
- Replace NLTK reader with a minimal direct parser over WordNet 3.0 index.noun and data.noun only. Read lemma-to-synset offsets from index.noun; parse noun synset hypernym (@) and instance-hypernym (@i) pointers from data.noun. Use only those edges and shared offsets for the registered categories.
- Report index parse/build time and memory; then separately report first probe and repeated warm relation checks. Store the adapted implementation and all raw probe outputs. This is a project lexical adapter, not NLTK or the historical NatLog system.
- Remove NLTK as a required dependency for the repaired attempt. Any parser mismatch or known-answer discrepancy remains fixed as a failure and requires a further prospective amendment before changing the probe set.

The repaired result can establish only that the official DB-only bytes are locally queryable through the frozen minimal interface and quantify that interface's resource cost. It cannot establish the meaning/accuracy of all WordNet senses, five-label NatLog relation quality, or benchmark coverage.
