# R89 translation-family metadata preflight

Date: 2026-12-07. **PASS_METADATA_GROUPING_INPUT, narrow scope.** This is a label-blind source-family grouping result, not an independent split, task adequacy result, or H1/H2/H3 experiment.

## Frozen source and procedure

The preregistered [amendment 004](../../../research/R89_TATOEBA_LINK_EXPORT_PREFLIGHT.md) used the official Tatoeba `links.tar.bz2` translation-link export. The direct resource was 151,097,029 bytes with the frozen `Last-Modified` header `Sat, 05 Dec 2026 06:15:17 GMT`, matching the official index. Its SHA-256 is `255e8287edfe15b2157588798bdbfaeae43e49dce9cca7ea7c1db712acf49be0`; the decompressed `links.csv` was 460,750,846 bytes with SHA-256 `09f9c4050e306033d8ecc588bf76159eba67932393571755ef5f97cf93f29b17`. The archive itself and full edge list were held only in a temporary directory and deleted after the run.

Only two integer IDs per link row were parsed. The complete current link graph was reduced to connected components using a custom disjoint-set implementation, then independently replayed with NetworkX `UnionFind`. Both implementations parsed 28,738,584 rows and produced exactly the same partition for all 371 target IDs. No sentence text, labels, or audio were read or emitted during this link-graph run. A later unplanned repository-issue review exposed 18 examples that exactly match the corpus; the separate [containment report](../r89_issue_example_containment_20261207_r1/README.md) quarantines 17 rights-verified rows/components. `link_components.json` retains only each verified sentence hash, Tatoeba ID, subset component key, and subset component size, plus aggregate source fingerprints.

## Observed grouping

The 371 rights-verified candidate records fall into **367 current Tatoeba link components**: 366 singleton records and one component of five records. This provides a deterministic grouping input for a later label-blind split protocol. It does not prove independence from semantic duplicates, paraphrases, shared annotation templates, deleted links, or source relations absent from the 2026-12-05 snapshot. The seven unresolved UP rows remain excluded; the full 378-row provenance gate remains `UNCERTAIN_OR_FAIL`.

## Reproduction

```bash
python scripts/profile_tatoeba_link_components.py \
  --adjudication results/up_gold_sentence_provenance_preflight_20261207_attempt002/adjudication.json \
  --output /tmp/r89-link-components.json
sha256sum -c results/r89_translation_family_preflight_20261207_r1/SHA256SUMS
```

The script downloads the official export only when its byte length and `Last-Modified` match the preregistration; it creates and deletes temporary source files automatically. Do not use the output as a train/dev/test split. Next audit the UP Gold annotation protocol and label schema without scoring; separately preregister rights-based row eligibility, component-grouped fit/development/confirmation partitions, parser and baseline-adequacy gates. H1/H2/H3 remain `NOT_RUN`.
