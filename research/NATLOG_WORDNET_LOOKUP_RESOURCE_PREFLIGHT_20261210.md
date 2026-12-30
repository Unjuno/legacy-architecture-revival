# WordNet 3.0 lexical lookup resource preflight

Date: 2026-12-10. Initial status before database access: **PREREGISTERED_RESOURCE_ONLY_SYNTHETIC_QUERIES**. The original NLTK adapter failed in attempt001; amendment002 records the distinct direct-reader attempt and its limited outcome.

## H / T / D / C / U

- **H:** The licensed Princeton WordNet 3.0 database can supply local synonym/hypernym features at measurable lookup and memory cost. This preflight measures a small noun-only all-senses relation adapter, not NatLog accuracy.
- **T:** Fetch only the official database-only archive `https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz` (official directory currently reports 10M; HEAD is 10,518,425 bytes). Verify size and archive SHA-256 before extraction. Keep archive/extracted database outside the repository in `/tmp`, retain its license notice there, install pinned NLTK in an isolated environment, and use only WordNet 3.0. Measure cold corpus-reader/index access, ten frozen synthetic lemma-pair probes, 10,000 repeated warm local lookups, extraction time/size, and fresh-worker peak RSS. Do not fetch WHiC/FraCaS rows or use WordNet example sentences as evaluation data.
- **D:** `PASS_LOOKUP_RESOURCE_PROFILE_ONLY` requires exact size/hash archival, valid local reader, all frozen probes return structured outputs, and repeated queries complete with finite timing/RSS. No lexical accuracy, five-label mapping, or benchmark result is implied. Preserve any hash or known-answer mismatch as a failure and amend before changing the probe set.
- **C:** WordNet has polysemy, lexical gaps and WordNet's own sense inventory. The all-senses existence rule overstates context-free relations; warm repeated lookups are cache-friendly; Python/NLTK behavior and hardware affect costs. Noun-only probes omit verb/adjective route behavior.
- **U:** This excludes WHiC parser/model processing, actual target words, license compatibility of the derived WHiC data as a whole, full answer composition, frequency of each relation, index building on different software, H1/H2/H3 and energy.

## Frozen lexical probes

Use noun-only pairs and a local WordNet reader. Return `EQUIVALENT` for a shared synset, `LEFT_ENTAILS_RIGHT` if a left synset reaches a right synset through hypernym/instance-hypernym edges, `RIGHT_ENTAILS_LEFT` for the reverse, otherwise `NO_DIRECT_SYNSET_OR_HYPERNYM`. If multiple categories fire, preserve the complete observed category set rather than forcing one label. The probe pairs and broad purpose were frozen, but exact expected category per pair was not: after-run labels are exploratory, and attempt002 passes only the resource/output-structure gate.

| Left lemma | Right lemma | Purpose / expected observable |
|---|---|---|
| `dog` | `animal` | Broad noun hypernym direction |
| `animal` | `dog` | Reverse-direction control |
| `poodle` | `dog` | Narrow subtype direction |
| `oak` | `tree` | Plant hypernym direction |
| `tree` | `oak` | Reverse-direction control |
| `car` | `automobile` | Synset equivalence |
| `automobile` | `car` | Equivalence symmetry |
| `dog` | `cat` | Related common hypernyms but no direct hypernym relation expected |
| `entity` | `dog` | Very broad hypernym / deep traversal |
| `unknownlemmalegacyprobe` | `dog` | Out-of-vocabulary failure/empty-sense path |

Perform 1,000 repetitions per pair after warm-up, with a fresh reader process and instrumented cache behavior. Report first-query time separately from warm median/p95; do not treat repeated-pair cache throughput as a unique-lemma production estimate.

## License and preservation

The official [WordNet 3.0 license page](https://wordnet.princeton.edu/license-and-commercial-use) states: “Permission to use, copy, modify and distribute this software and database and its documentation for any purpose and without fee or royalty is hereby granted,” subject to preserving the notice and disclaimer on all copies, including internal-use modifications. Required notice: `WordNet 3.0 Copyright 2006 by Princeton University. All rights reserved.` Preserve the complete disclaimer and do not use Princeton's name in advertising. Keep database bytes out of Git; record exact source, byte size and digest, and include the notice in the result report.

The current-version page returned HTTP 403 in a metadata HEAD request. The version-specific official directory and exact archive URL responded successfully; the archive payload must still be hash-checked before use.
