# Static noun lemma adapter attempt001

Status: **FAIL_HARNESS_IMPORT_AND_STATUS_AGGREGATION**, with expected fixture values observed. The first invocation failed because the shared provider module imported scikit-learn at top level, preventing the spaCy-only runtime from loading the WordNet/POS adapter. Learning dependencies were made lazy. The next invocation observed `dogs → dog` and NOUN gating, and rejected the VERB case without a WordNet call, but its aggregator incorrectly treated integer `wordnet_lookups: 0` as requiring Boolean `true`. Both failures are retained in `aggregator_failure_observed.json` and the tool transcript; no WordNet database or benchmark rows were accessed.

The corrected rerun is [attempt002](../natlog_noun_lemma_adapter_20261210_attempt002/README.md).
