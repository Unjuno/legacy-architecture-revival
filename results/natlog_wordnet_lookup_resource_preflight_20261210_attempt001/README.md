# WordNet resource preflight attempt001

Status: **FAIL_READER_MISSING_LEXNAMES**. The official database-only archive was hash-verified and extracted to `/tmp`, but the registered NLTK 3.9.2 `WordNetCorpusReader` could not initialize because WNdb-3.0 does not include `lexnames`. No lemma lookup/query completed. The failure is preserved; no extra archive was fetched. See [amendment002](../../research/NATLOG_WORDNET_LOOKUP_RESOURCE_PREFLIGHT_AMENDMENT_002_20261210.md) for the narrow direct-reader repair.

The official package contains nine database files (35,336,540 uncompressed bytes). NLTK expects additional support files not present in the database-only release. This is an adapter/package-boundary failure, not evidence about WordNet coverage or H1.

Reproduction record: the exact failing runner is `runner_nltk_reader.py`; captured failure and stderr are `failure.json` and `raw_stderr.txt`. Environment was Python 3.12.14, NLTK 3.9.2, Linux `Linux-6.18.64-x86_64-with-glibc2.41`. The archive SHA-256 is recorded in the amended attempt002 `archive_metadata.json`; its downloaded bytes were kept outside Git. No query ran. This first attempt is preserved as a failed adapter run; attempt002 is a separate reader implementation.

The runner depends on `nltk==3.9.2`; Python runtime was 3.12.14. No other third-party package was used by the runner.
