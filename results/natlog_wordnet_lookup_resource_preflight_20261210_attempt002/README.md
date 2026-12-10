# WordNet lookup resource preflight attempt002

Status: **PASS_LOOKUP_RESOURCE_PROFILE_ONLY**. The official Princeton WordNet 3.0 database-only archive passed exact size/hash checks, was extracted only under `/tmp`, and the amended minimal parser passed all ten frozen synthetic probes. No WHiC/FraCaS rows or WordNet example sentences were opened. The failed NLTK adapter remains in [attempt001](../natlog_wordnet_lookup_resource_preflight_20261210_attempt001/README.md).

## Asset and license

The official archive URL returned HTTP 200, 10,518,425 bytes, ETag `"a07f99-42fe72e257440"`, Last-Modified `Mon, 07 May 2007 20:31:05 GMT`; SHA-256 is `658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8`. It contains nine WordNet database files totaling 35,336,540 uncompressed bytes. Fresh extraction took 0.248 s. The official current-version page returned HTTP 403 for HEAD, but the versioned 3.0 directory/archive and official license page were accessible.

The official license permits use/copy/modify/distribution without fee or royalty, subject to retaining the copyright notice and disclaimer on all copies, including internal-use modifications; Princeton's name cannot be used in advertising. The full notice is preserved in [LICENSE_NOTICE.txt](LICENSE_NOTICE.txt). The archive and extracted DB remain outside Git.

## Resource profile

The repaired reader directly parses only `index.noun` and `data.noun` and follows noun `@`/`@i` edges. It built a 117,798-lemma map and 82,115-noun-synset graph with 84,427 hypernym edges. Index parsing took 0.315 s; graph parse took 0.215 s; the first frozen pair lookup took 0.060 ms. Ten thousand warm calls over the same ten pairs had 0.00169 ms median, 0.00704 ms p95 and 398,870 calls/s. Peak RSS was 54,780 KiB. These calls are strongly cache-friendly and **not** unique-lemma production throughput.

The ten frozen query pairs each returned a structured result. A follow-up label review found the expected broad directions for dog/animal, poodle/dog, oak/tree, car/automobile, dog/cat and the OOV probe. However, the preflight froze the pair list and broad purpose, not an exact per-pair expected-category table; these label interpretations are post-run exploratory checks and are not a confirmatory pass or accuracy estimate.

## Limits and next gate

This is a noun-only project adapter over selected WordNet pointers. It does not implement adjective antonyms, verbs, word-sense disambiguation, full static feature mapping, five-label composition, parser integration, WHiC coverage, accuracy, H1/H2/H3 or energy. The all-senses relation rule can overstate lexical entailment under polysemy. The NLTK attempt failure remains preserved; the custom reader is a distinct implementation.

Before any benchmark data access, decide whether to use the custom database reader or another fully licensed support package, define how multi-sense conflicts and antonyms map to the five-label algebra, and quantify actual supported target coverage from metadata first. Overall research remains **ACTIVE / NOT COMPLETE**.


See [outcome qualification addendum](OUTCOME_QUALIFICATION_ADDENDUM_001.md): exact expected labels were not fully frozen before this run, so the pair label review remains exploratory. The resource and output-structure gate alone passes.
