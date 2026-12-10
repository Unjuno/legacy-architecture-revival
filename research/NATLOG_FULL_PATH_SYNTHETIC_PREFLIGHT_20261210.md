# NatLog complete-path synthetic preflight — attempt001

Date: 2026-12-10. Status: **PREDECLARED MECHANICS / ROUTE-WIRING CHECK; NO CORPUS OR LEARNED LEXICON.** This test connects the existing parser, monotonicity adapter, token alignment, synthetic lexical relation provider, five-relation composition table, and a project-declared entailment answer decoder.

## H / T / D / C / U

**H — falsifiable hypothesis.** The frozen lightweight route can process two one-substitution sentence pairs end-to-end using pinned spaCy parsing and supplied synthetic concept extensions: an upward `some`-restrictor case returns `YES`, and a downward `every`-restrictor case returns `NO`. It must expose every stage and reject unsupported edit shapes.

**T — minimum test.** Run these two exact pairs with artificial finite concept extensions. Use exact target surface forms; parse both sentences with the hash-verified `en_core_web_sm` 3.8.0 model; project premise-side polarity; align lemmas; derive lexical inclusion from only the supplied sets; map through NatLog's polarity law; compose all edit labels using the already audited conservative table; decode the direction-specific entailment answer. Record stage outputs and stage/total process time. No data rows, real lexical resource, model fitting, or external inference call.

| Case | Premise | Hypothesis | Target pair | Synthetic extensions | Expected polarity | Expected relation | Expected answer |
|---|---|---|---|---|---|---|---|
| U1 | Some dog barks. | Some animal barks. | dog → animal | dog={d1}; animal={d1,d2} | UP | `@` | YES |
| D1 | Every dog barks. | Every animal barks. | dog → animal | dog={d1}; animal={d1,d2} | DOWN | `A` | NO |

The phrase-level answer map is a project convention: `@`/`=`→YES, `A`/`|`→NO, `#`→UNKNOWN. The two test cases exercise only `@` and `A`; other answer classes are not evaluated.

**D — decision.** `PASS_ROUTE_WIRING_ONLY` requires both full paths to terminate with their expected polarity, lexical direction, composed relation and answer, with all stages recorded and no unsupported alignment operator. Any missing/mismatching stage is FAIL; import/parser/setup failure is NOT_RUN. Runtime is descriptive only; no speed gate or architecture advantage is claimed.

**C — competing explanations.** The synthetic lexical provider supplies gold inclusion directly and the sentences were selected to fit the current supported grammar. The project answer map may differ from FraCaS conventions. A correct tiny route may conceal unsupported edits, multi-premise inference, parser errors, ambiguity, lexical sense shift, or poor natural-data coverage.

**U — uncertainty.** Two authored examples cannot estimate accuracy or coverage. No independent semantic annotator, real WordNet lookup, learned WHiC classifier, exact NatLog parse-span alignment, historical executable, competing neural route, seeds, or uncertainty interval. This run tests route connectivity and detects missing code, not H1/H2/H3 or performance.

## Measurement boundary

Record model-load startup separately from the full two-request process. Per-case timings include tokenization/parser, polarity, alignment, lexical map, composition and answer decoding. The measurement is too small for comparative speed conclusions. Before any dataset payload, separately decide whether unsupported edit operators and the proposed static lexical fallback cover enough of the fixed 75-item suite, and profile five-seed CPU training and full-path memory under the available budget.
