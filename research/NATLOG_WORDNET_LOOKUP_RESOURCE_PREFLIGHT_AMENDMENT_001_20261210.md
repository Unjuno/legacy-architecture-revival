# WordNet lookup resource preflight amendment001

Date: 2026-12-10. Filed before archive extraction or database queries. The official tarball was downloaded and its archive byte count and compressed SHA-256 checked under the parent plan; only the tar member names/sizes were inspected. No member content was extracted or read.

## Frozen software and method details

- Python 3.12.14, NLTK 3.9.2 in an isolated environment; database reader is nltk.corpus.reader.WordNetCorpusReader rooted at the extracted dict/ directory. No NLTK corpus downloader, Open Multilingual WordNet, model service, or dataset rows.
- Extract only to /tmp/legacy-wn30/dict; preserve the complete official notice in the result report and local temporary directory. Do not add DB bytes to Git.
- For each frozen noun pair, fetch all noun synsets. An exact shared synset marks EQUIVALENT; a left synset reaching a right synset through hypernyms() and instance_hypernyms() marks LEFT_ENTAILS_RIGHT; apply the reversed traversal for RIGHT_ENTAILS_LEFT. Keep every category that fires. Empty synset list for unknownlemmalegacyprobe is an expected OOV path.
- Reader construction, first query, and warmed query timing are separate. Warm measurement is 1,000 repetitions ×10 pairs in one fresh worker. Report p50/p95, total time, RUSAGE_SELF.ru_maxrss, archive/extracted bytes, and local DB filenames. The result is a local resource screen only.
- The printed 10M directory size is superseded by exact official response metadata: Content-Length=10518425, HTTP 200, ETag "a07f99-42fe72e257440", Last-Modified Mon, 07 May 2007 20:31:05 GMT; observed archive size is 10,518,425 bytes and compressed SHA-256 is 658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8.

This amendment does not authorize access to WHiC/FraCaS payloads, model fitting, benchmark evaluation, or publication of the database. Known-answer mismatch remains a failed diagnostic; do not change probe expectations after seeing output.
