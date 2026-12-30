# bAbI Task 15 generator lineage audit

This source-only cycle found that the pinned generator repository calls itself a rewrite of the original public-data generator and says exact dataset reproduction is not possible. The v1.2 loader names this repository but does not bind the English Task 15 archive member to a generator commit. Result: `DOCUMENTED_LINEAGE_NOT_FOUND`; a rewrite relationship is documented, but exact lineage remains unresolved.

The source details, hashes, and implications for train attempt 001 are in [`REPORT.md`](REPORT.md) and [`source_manifest.json`](source_manifest.json). No new dataset member or example was accessed and no model was run. This does not establish an architecture result; the overall objective remains ACTIVE / NOT COMPLETE.
