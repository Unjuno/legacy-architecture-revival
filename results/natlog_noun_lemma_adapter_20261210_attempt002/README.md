# Static noun lemma adapter attempt002

Date: 2026-12-10. Status: **PASS_NOUN_LEMMA_ADAPTER_MECHANICS**.

Under spaCy and `en_core_web_sm` 3.8.0, the unique plural target `dogs` was parsed as NOUN and passed to the lexical spy as lemma `dog`; `animals` mapped to `animal`. The unique target `dogged` in “They dogged him” parsed as VERB and abstained without a lexical-provider call. The adapter imports in the isolated spaCy environment without scikit-learn because training-only dependencies are now lazy-loaded.

This is a two-case parser/adapter mechanics check. It does not measure morphology or POS accuracy, WordNet coverage, benchmark quality, or efficiency. No WordNet files/queries or benchmark data were used. See the raw output and [Amendments 006–007](../../../../research/NATLOG_PROVIDER_ADAPTER_AMENDMENT_006_20261210.md).
