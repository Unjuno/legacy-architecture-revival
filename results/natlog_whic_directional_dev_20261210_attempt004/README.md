# WHiC directional development diagnostic — attempt004

**Status: `POSTHOC_DIRECTIONAL_DEV_DIAGNOSTIC_COMPLETE`; hash-verified replay of attempt003's analysis.** This run adds an explicit check of all 14 saved fit artifacts before using them and records each artifact hash, both WordNet data hashes, parser/model versions and CPU identity. All ten saved forward predictions reproduce exactly. The resulting per-seed metrics and directional status counts match attempt003 exactly; no refit, new data access, threshold change, or test/FraCaS access occurred.

| Route | Direct forward accuracy | Routed lexical-UP accuracy (abstentions wrong) | Coverage |
|---|---:|---:|---:|
| A strict parsed-noun WordNet route | — | 32.99% | 99.14% |
| B MiniLM + reverse query + shared fallback | 80.13% | 33.78% | 99.20% |
| C TF-IDF + reverse query + shared fallback | 83.32% | 32.99% | 99.14% |

This is a repeated posthoc development diagnostic on machine-generated lexical labels, not an H1 evaluation or sentence-level Natural Logic run. It excludes cached MiniLM feature extraction, parser/alignment of premise/hypothesis pairs, and full answer composition. Attempts001–003 remain preserved; attempt001 is the import failure, attempt002 lacks the matched A report, and attempt003 first includes it. Attempt004 is the most complete artifact-bound replay.
