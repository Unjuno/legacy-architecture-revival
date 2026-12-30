# Amendment 001 — shared A/B/C lexical-provider interface mechanics

Date: 2026-12-10. Status before run: **PREREGISTERED DATA-FREE INTEGRATION AUDIT; NO WHiC/FraCaS ROWS, LABELS, OR WORDNET QUERIES.**

## H / T / D / C / U

- **H:** A static lexical provider (A) and two contextual binary entailment providers (B/C) can supply a typed lexical-relation result to the same frozen parser, token alignment, scope, NatLog polarity map, five-relation composition, and answer decoder. Unsupported or conflicting evidence will fail closed rather than invent a NatLog relation.
- **T:** Use the pinned spaCy `en_core_web_sm` 3.8.0 parser and existing shared engine components on authored sentence pairs. Exercise UP and DOWN target substitutions, reversed lexical direction, a B/C no-positive fallback into the shared A static provider, conflicting WordNet-like per-sense evidence, contradictory bidirectional classifier positives, and unsupported multi-edit alignment. The B/C adapter obtains both directed binary predictions by querying the same provider on the original and swapped target/context pair. A positive in both directions is ambiguous, not equality; neither positive requests the frozen static fallback; one positive gives one directed lexical relation. Feed all results to the exact same engine function and composition table.
- **D:** `PASS_SHARED_ENGINE_MECHANICS_ONLY` requires A/B/C to match the declared outputs on the valid fixtures, show the same ordered engine stages, exercise static fallback only on B/C no-positive evidence, retain ambiguity as unsupported, and reject unsupported edits. Record parser/model versions, hashes, run time and peak RSS. No accuracy or efficiency gate is attached.
- **C:** All providers return authored synthetic evidence; this does not validate WordNet coverage, WHiC classifier quality/calibration, real-context transfer, or answer conventions. A shared function cannot prove identical online costs or prove historical NatLog equivalence.
- **U:** Data-derived coverage, static fallback ambiguity rates, WHiC pair leakage, model thresholds, exact FraCaS scope compatibility, and the full five-seed joint A/B/C budget remain unknown. A pass does not open any benchmark payload.

## Frozen conventions

1. A unique per-sense relation is retained; two or more distinct categories across senses return `AMBIGUOUS_MULTISENSE`. No relation in the WordNet static inventory returns `UNSUPPORTED_NO_STATIC_RELATION`; it does not imply `#` or `|`.
2. For B/C, forward-only prediction yields `PREMISE_ENTAILS_HYPOTHESIS`; reverse-only yields the converse. Both positive predictions yield `AMBIGUOUS_BIDIRECTIONAL_PREDICTIONS`, not `=`. Neither positive prediction calls the same static provider as fallback. A fallback with no unique relation abstains.
3. Only one content-word substitution at a supported monotone site is eligible. Insertions, deletions, multiple substitutions, nonmonotone/unsupported scope, missing or nonunique target, invalid provider evidence, or ambiguous evidence abstain before answer decoding.
4. The phrase-to-answer map remains a project convention; all known test cases use only the primary paper's conservative five-label composition completion already archived at `results/natlog_five_relation_mechanics_20261210_attempt001/audit.json`.

This amendment does not register H1/H2/H3 and does not authorize WHiC/FraCaS content access. Next gate after a mechanics pass: independent source review and a candidate-scope/fallback estimate before any payload decision.
