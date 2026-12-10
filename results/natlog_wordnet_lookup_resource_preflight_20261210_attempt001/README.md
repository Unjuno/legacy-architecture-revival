# WordNet resource preflight attempt001

Status: **FAIL_READER_MISSING_LEXNAMES**. The official database-only archive was hash-verified and extracted to `/tmp`, but the registered NLTK 3.9.2 `WordNetCorpusReader` could not initialize because WNdb-3.0 does not include `lexnames`. No lemma lookup/query completed. The failure is preserved; no extra archive was fetched. See [amendment002](../../research/NATLOG_WORDNET_LOOKUP_RESOURCE_PREFLIGHT_AMENDMENT_002_20261210.md) for the narrow direct-reader repair.

The official package contains nine database files (35,336,540 uncompressed bytes). NLTK expects additional support files not present in the database-only release. This is an adapter/package-boundary failure, not evidence about WordNet coverage or H1.
