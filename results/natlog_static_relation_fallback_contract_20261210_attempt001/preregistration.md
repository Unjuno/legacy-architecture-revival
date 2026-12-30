# NatLog static relation and fallback contract

Date: 2026-12-10. Status: **PREREGISTERED_MECHANICS_ONLY; NO_WORDNET_QUERY_OR_BENCHMARK_DATA**.

## H / T / D / C / U

- **H:** A small deterministic contract can preserve multi-sense WordNet relation ambiguity and return explicit unsupported states for nonmonotone or unimplemented lexical cases without changing the five-label NatLog relation algebra.
- **T:** Feed a frozen set of structured, hand-authored per-sense relation evidence (no WordNet reader, corpus rows, model, or new lexical queries) into a pure adapter. Test equivalent-only, directional-only, conflicting-direction, equivalent-plus-directional, no-relation, OOV, nonmonotone, and invalid-input cases.
- **D:** PASS only if every frozen case returns its exact declared typed result; ambiguous or unsupported evidence must never be collapsed into `@`, `A`, `=`, `#`, `|` or a sentence answer. Invalid evidence must fail closed. The prior five-label composition table remains outside this adapter.
- **C:** This only validates interface behavior; the hand-authored evidence may fail to reflect WordNet pointer semantics, actual lexical coverage, contextual senses, or NatLog's historical implementation. A conservative abstention policy may sharply reduce coverage.
- **U:** No accuracy, coverage, runtime advantage, H1/H2/H3, historical cause, or full-path claim. The exact semantic mapping of WHiC positives to NatLog relations remains a project assumption.

## Frozen evidence contract

Input consists of one or more per-sense observations from `{EQUIVALENT, LEFT_ENTAILS_RIGHT, RIGHT_ENTAILS_LEFT}`. These three findings are retained as a set across senses. No finding maps to a typed `FALLBACK_REQUIRED` result; both directions or equivalence co-occurring with another relation produce `AMBIGUOUS_MULTISENSE`. The adapter maps a unique relation through polarity: equality is invariant; directional relations swap for DOWN. NONMONOTONE always returns `UNSUPPORTED_NONMONOTONE`. OOV is distinct from a valid pair with no direct relation. No fallback may fabricate a five-label answer.

Frozen case table is embedded in `experiments/natlog_h1/audit_static_relation_fallback_contract.py`. It is committed before execution. The table uses authored evidence arrays rather than querying the database, so it cannot retroactively validate attempt002's observed labels.

## Next gate

If mechanics pass, the next amendment must independently review WordNet pointer/sense semantics and define a defensible sense-conflict policy before a new, preregistered lexical probe. Only after that review may we estimate static route coverage from licensed metadata or advance a data gate. Overall objective remains **ACTIVE / NOT COMPLETE**.
