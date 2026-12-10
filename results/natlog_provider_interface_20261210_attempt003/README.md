# NatLog shared lexical-provider interface — attempt003

**Status: `PASS_SHARED_ENGINE_MECHANICS_ONLY`; no WHiC/FraCaS rows or labels, WordNet queries, or learned model fit.** This follows and preserves the reporting failure in [attempt001](../natlog_provider_interface_20261210_attempt001/README.md) and the incorrect call-count expectation in [attempt002](../natlog_provider_interface_20261210_attempt002/README.md). Amendment002 preregistered the corrected valid/unsupported call inventory before this run.

## What passed

Using pinned spaCy `en_core_web_sm` 3.8.0 and the existing five-label composition table, A static, B dense-context-stub and C sparse-context-stub all passed the same executor and produced matching results for:

1. UP `dog → animal`: `@` / YES.
2. DOWN `dog → animal`: `A` / NO.
3. Reversed lexical direction in UP: `A` / NO.
4. B/C no-positive evidence calling the same static fallback as A: `@` / YES.
5. Conflicting static senses and contradictory bidirectional B/C positives: `UNSUPPORTED_AMBIGUOUS`.
6. An inserted-token alignment outside the registered single-substitution path: `UNSUPPORTED_ALIGNMENT_SHAPE`, with zero A/B/C relation-provider calls.

All providers share the exact stage trace `tokenize_parse_and_label_normalization → premise_scope → token_alignment → lexical_provider_and_polarity_map → five_relation_composition → answer_decoding`. For valid B/C cases the contextual provider is queried on the original and swapped target/context pair; unsupported alignment abstains before any query. All six provider-route fixtures and both direct directional-evidence contract checks passed (eight check rows total).

Parser startup was 0.488s; total process time 0.602s for six authored cases; peak RSS 138,112 KiB. These are implementation mechanics measurements only, not comparative latency, because B/C are deterministic stubs and no classifier, MiniLM call, WordNet database, or corpus content was loaded.

## Limits / next gate

The test demonstrates a common typed interface and conservative ambiguity/fallback behavior. It does not validate WordNet pointer coverage, ambiguity rates, WHiC quality, parser accuracy on real sentences, FraCaS item coverage, any H1/H2/H3 claim, or historical NatLog equivalence. Next: implement actual A/B/C provider adapters behind this interface, verify static WordNet sense policy and the train-only WHiC leakage/schema audit, then make a committed go/no-go decision before benchmark payload access. Overall objective remains ACTIVE / NOT COMPLETE.

Reproduce with:

```sh
PYTHONPATH=. /tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.run_provider_interface_mechanics
```
