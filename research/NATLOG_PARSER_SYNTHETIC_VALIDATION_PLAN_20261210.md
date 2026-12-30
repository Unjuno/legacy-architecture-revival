# NatLog pinned-parser synthetic validation plan — attempt002

Date: 2026-12-10. Status: **PREDECLARED EXPLORATORY MECHANICS CHECK; NOT A LINGUISTIC ACCURACY STUDY.** The prior attempt001 failure remains immutable. This plan fixes inputs and decisions before running the new parser probe or changing the adapter.

## H / T / D / C / U

**H — falsifiable hypothesis.** With the exact spaCy `en_core_web_sm` 3.8.0 asset already SHA-256 verified in attempt001, the dependency-to-polarity adapter can produce the registered polarity for each in-coverage target, while the parser output also matches the registered target POS and dependency relation. In a simple `if` sentence with one `not` in each clause, each clause-local negation will affect only targets in that clause. Multiple negations attached to the same clause predicate remain out of scope and must return `UNSUPPORTED`.

**T — minimum test.** Use only the eleven exact synthetic cases in Table 1. Do not access FraCaS, WHiC, WordNet database files, or other corpus/model resources. Add one adapter rule allowing at most one root-clause negation and one recognized `if`-antecedent negation, each attached directly to its clause predicate. Keep duplicate negations on one predicate fail-closed. Map target tokens by exact surface form. For every case, record the full spaCy dependency tree, target `pos_`, `dep_`, adapter polarity/operators/reason, one-process wall time and process peak RSS. Do not change the model, fixture wording, target, labels, or acceptance threshold after the run.

**D — decision.** `PASS_SYNTHETIC_INTERFACE_ONLY` requires all 11 rows to match target token count, target POS, dependency relation, and expected adapter output exactly. Any mismatch is `FAIL`; execution/setup failure is `NOT_RUN`. A pass establishes only that this parser's output can enter the tested narrow adapter on these authored examples. It is not parser accuracy, linguistic generalization, benchmark quality, historical NatLog fidelity, H1/H2/H3, or efficiency evidence.

**C — competing explanations.** Correct outputs may follow from simple constructions selected to fit the supported grammar; the tree may be biased toward this parser's training conventions; expected analyses may be wrong; and the adapter's authored tests share an author with this protocol. A mismatch may be specific to short synthetic wording or this parser version rather than a general dependency-parse limitation.

**U — uncertainty.** Eleven authored sentences, one parser model, no independent annotator, no corpus-level coverage sample, and no phrase-structure parser comparison. Runtime includes model startup; no alignment, lexical retrieval, relation composition, or answer decoder is present. No statistical generalization estimate is possible.

## Table 1 — frozen cases

| ID | Sentence | Exact target | Expected POS | Expected dependency | Expected output |
|---|---|---|---|---|---|
| S1 | A dog barks loudly. | loudly | ADV | advmod | UP |
| S2 | A dog does not bark loudly. | loudly | ADV | advmod | DOWN |
| S3 | If stocks rise, dogs bark. | rise | VERB | advcl | DOWN |
| S4 | If stocks do not rise, dogs bark. | rise | VERB | advcl | UP |
| S5 | If stocks rise, dogs do not bark. | rise | VERB | advcl | DOWN |
| S6 | If stocks do not rise, dogs bark. | stocks | NOUN | nsubj | DOWN |
| S7 | If stocks do not rise, dogs bark. | bark | VERB | ROOT | UP |
| S8 | If stocks do not rise, dogs do not bark. | rise | VERB | advcl | UP |
| S9 | If stocks do not rise, dogs do not bark. | bark | VERB | ROOT | DOWN |
| S10 | If every stock rises, dogs bark. | stock | NOUN | nsubj | UP |
| S11 | Dogs chase some cats. | cats | NOUN | obj | UNSUPPORTED |

`ROOT` denotes spaCy's literal root label. The unsupported object-quantifier target is a negative control for coverage handling, not a parser failure. `if` contributes DOWN only inside its antecedent; its direct subject inherits that conditional sign. The adapter's fixed-count `every` restrictor is DOWN, so its composition with conditional DOWN yields UP for S10.

## Interpretation boundary

This is an implementation-compatibility probe over invented sentences. No sentence is sampled from, paraphrased from, or selected using FraCaS/WHiC. Do not alter the registered screen thresholds after seeing output. Preserve every result, including setup errors and failures. This plan does not authorize corpus access, model fitting, or claims about the historical cause of NatLog's reported performance.
