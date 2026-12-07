# R90 Amendment 001: freeze the surface task and parser contrast

Registered: 2026-12-07, before any R90 data generation. This amendment finalizes the candidate-screen surface task while preserving the H/T/D/C/U hypothesis and decision thresholds in [the R90 design preregistration](R90_FAUSTUS_RELATION_ACQUISITION_H1_DESIGN.md). No fit/dev or confirmation records exist.

**Status note (added by reference):** A later fairness audit supersedes the A/B comparison interpretation below. The OOV-only parser contrast is diagnostic, not a competent-parser H1 comparison. See [Amendment 002](R90_AMENDMENT_002.md). The original text is retained to preserve the design history.

## Input and labels

Each story is a set of one-clause assertions over two entity names. A shared, deterministic entity recognizer extracts the names; the parser must emit a typed base-relation triple and its direction. The only base relations are `parent(subject, object)`, symmetric `sibling`, and symmetric `spouse`. Queries use the fixed query renderer for `grandparent`, `aunt_uncle`, or `step_parent`; the same query parser and same marker engine are used for A, B, and O. Queries and labels are not emitted as separate training examples.

The registered fit surface families are:

- Parent: “X is the parent of Y”; “X is a parent to Y”; “Y is the child of X”; “Y is X’s child”.
- Sibling: “X and Y are siblings”; “X is a sibling of Y”; “Y is X’s sibling”.
- Spouse: “X and Y are married”; “X is married to Y”; “X and Y are spouses”.

The registered development-only lexicalization families, absent from the parser-A lexicon and fit rows, are:

- Parent: “Y is the offspring of X”; “X is the progenitor of Y”.
- Sibling: “X and Y are brothers”; “X and Y are sisters”.
- Spouse: “X wed Y”; “X is the spouse of Y”.

For this synthetic task, brother/sister phrases map to the gender-neutral symmetric `sibling` predicate. This is an explicit formal convention; the generator does not imply any gender from the entity names. Each development query's proof or critical negative distractor must contain at least one development-only lexicalization, so parser A is measured on the declared generalization condition rather than on irrelevant held-out wording.

## Parser A and learned B

Parser A uses deterministic regex/syntactic patterns and the fit lexical inventory above. It handles direct parent direction, child inversion, and symmetric sibling/spouse syntax. It returns `UNPARSED` for the six development-only lexicalizations; no fallback relation guesses are allowed. B uses the pinned MiniLM encoder and a linear edge-label/direction decoder trained only on the fit partition; entity names are extracted by the shared recognizer. Both routes feed the same fixed R90 marker executor. O uses generator edge truth and the same executor.

## Data and decision details retained from the base registration

The planned screen remains 2,000 fit and 800 development stories, with three fixed B seeds (17, 29, 43), theory/proof groups and entity names disjoint across partitions, no duplicate normalized assertion/query pairs, and at least one held-out proof-composition lineage plus the held-out lexicalizations above. All fixtures and every generated answer must agree with the separate relational-join oracle. D is unchanged: A must score 65–99.49%; each B seed at least 95% and at least 5 percentage points over A; O exactly 100%. A ceiling, inadequate B, mechanics failure, or any other outcome is handled exactly as in the base registration. This screen still does not authorize confirmation, H2, H3, or historical-cause claims.

## Risks

Some held-out forms may be less natural or semantically narrower than their stipulated relation. MiniLM may fail to transfer to them despite a valid task. Parser A is intentionally finite and should not be described as a full semantic parser. A later protocol may not broaden its lexicon after development results are opened. If independent review or a generator audit finds an ambiguity, correct it before data generation or reject the candidate; do not use labels to repair examples after generation.
