# R90 Amendment 002: fairness audit and split-role correction

Registered: 2026-12-07, before data generation or model fitting. This amendment supersedes the comparison interpretation in Amendment 001 where they conflict; it does not change the base 2,000/800 sample counts or numeric gates. No R90 language data or model outputs exist.

## Audit finding

Amendment 001 made every development-only lexicalization unparseable by A while requiring each B development proof or critical distractor to contain one. Thus any A/B gap would combine representation learning with an asymmetric lexicon/OOV treatment. That is not a fair test of H1. The six OOV forms and mandatory development condition are retained only as a separately reported lexical-transfer diagnostic, never as the primary H1 comparison or a basis for claiming superiority over a competent parser.

## Revised minimum comparison

Before data generation, implement and audit three views over the same frozen examples:

1. **A-core:** deterministic parser covering every registered fit and development surface form, including the six synonym forms. Its finite grammar and explicit relation/direction mapping must be frozen before generation. It may use the exact lexical inventory because the benchmark grammar is authored and declared; this is the competent-parser baseline.
2. **B-representation:** pinned MiniLM token representation plus a linear typed-edge/direction decoder, fit only on fit examples; same entity recognizer, canonical graph schema, marker executor and query route as A.
3. **A-fit-only diagnostic:** A restricted to fit lexemes, scored on the same development examples. This estimates the cost of unseen wording, and is explicitly not the competent-parser control.

Also report **O**, the generator graph truth passed through the same executor. It remains diagnostic, not a deployable system. Report exact relation/direction extraction and end-to-end query accuracy separately, including abstention/unparsed counts. Do not silently map abstentions to a guessed label.

The original gate can only be applied to A-core versus B if the task retains a meaningful challenge for both systems and an independently frozen adequacy rationale. If A-core is at ceiling, reject this H1 candidate before fitting B; do not substitute A-fit-only to rescue it. If A-core is below ceiling, the original threshold is not automatically valid: register a replacement decision rule and rationale before creating any data. Development outcomes may not be used to design parser coverage or change thresholds.

## Required data-free design screen

Add literal fixtures for every base relation, direction/inverse, symmetric order, each registered synonym, entity-name boundary, malformed/ambiguous input and no-match. A and the independent grammar oracle must agree on all expected triples. Implement the deterministic generator and group assignment before generation; verify entity and proof-theory separation, lexical-family reporting, duplicate normalization, and oracle agreement. Hash and commit grammar, parser, fixtures, generator and split code before producing rows.

Do not train MiniLM unless the parser-adequacy decision passes this pre-data gate. Asset revision, tokenizer, decoder, dependency lock, CPU/GPU backend and runtime route must be pinned first. No data are to be created if the strongest competent parser is known from the frozen grammar to be perfect and the registered H1 question cannot be tested.

## H/T/D/C/U status

- **H:** unchanged research question; no finding is implied by this amendment.
- **T:** corrected comparison roles above, preceded by a data-free A-core adequacy decision.
- **D:** current status `NOT_RUN`. No acceptance threshold has been changed; a candidate with ceiling A-core is rejected before model fitting. Any revised numeric threshold requires a dated amendment before data generation.
- **C:** the synthetic grammar may be too finite to distinguish systems; pretrained B may exploit English priors; the fit-only diagnostic intentionally measures OOV brittleness and is not an apples-to-apples parser comparison.
- **U:** there are no language records, model runs, performance or cost measurements. This amendment neither tests H1/H2/H3 nor establishes a historical failure cause.

## Consequences

Amendment 001 is preserved as the design history. Its OOV-only A/B result, if ever computed, must not be represented as the registered H1 candidate screen. R90 remains pre-data. H1/H2/H3 remain `NOT_RUN`.
