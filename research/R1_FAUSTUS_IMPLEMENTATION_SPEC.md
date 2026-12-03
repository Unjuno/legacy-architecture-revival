# R1 implementation specification: Norvig (1989) marker passing

Status: source-extracted specification; implementation not yet complete. The path grammar below is transcribed from the 1989 primary paper and must not be replaced by the distinct 1987 formulation.

## Source

Peter Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13, 569–620. DOI: [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4). Author-hosted full text: <https://www.norvig.com/marker-passing.pdf>.

Table 2 and Table 3 are on printed page 603; section 8.2 on printed page 604 describes marker-state propagation and the nine-state recognizer. Section 9.1 (printed p. 606) explains why double elaborations wait in the suggestion queue. Section 10 (printed p. 609) describes agenda evaluation of singles before competing alternatives and notes exhaustive combination search is exponential.

## Primitive path-half grammar (Table 2)

The paper uses `I`, `D`, `S`, `C`, `F`, and `V` as primitive link types, `-1` to mean traversal of an inverse link, and `*` for indefinite repetition. A marker path is read from its origin toward the collision.

| Path half | Regular-expression transcription |
|---|---|
| Elaboration | `I D* S C D*` |
| Ref | `I D*` |
| Filler | `F^-1 S^-1 I D*` |
| View | `I D* V D* C^-1` |
| Constraint | `I D* S` |

These patterns specify path shape only. They do not encode semantic plausibility or the content of the concepts.

## Interesting collision pairs (Table 3)

| Inference class | Path half 1 | Path half 2 |
|---|---|---|
| Double Elaboration | Elaboration | Elaboration |
| Elaboration | Elaboration | Ref |
| Reference Resolution | Ref | Ref |
| View Application | Constraint | View |
| Concretion | Elaboration | Filler |
| Relation Concretion | Elaboration | Filler |

The pair match only proposes a class-specific suggestion. In particular, Concretion and Relation Concretion share a pair and must be distinguished by the paper's class-specific criteria/examples; do not collapse them into one generic inference.

## Propagation semantics (section 8.2)

1. Preprocess useful path halves into a finite-state recognizer. The paper's FAUSTUS recognizer has nine states (four bits suffice to encode a state).
2. A newly introduced marker starts at the recognizer's START state and carries its state as it traverses semantic-network links.
3. At an ACCEPT state at concept `c`, register the marker on `c`'s property list under that accept property.
4. Check only markers registered under properties that pair with this accept property in Table 3; these and only these form useful collision candidates.
5. Continue only along outgoing links represented by the recognizer. Stop a marker when no recognizer transition applies, even if the concept has other outgoing graph links.

Implementation should retain marker origin and predecessor/path provenance so the two path halves can be recovered and audited. Duplicate marker states may be merged only where doing so preserves collision bookkeeping and candidate identity; this requires a test against the paper's property-list semantics.

## Agenda behavior to model

- Suggestions may be made, rejected, accepted, or deferred (algorithm steps 3–4, section 2).
- Explicit contradiction can reject a suggestion. Competing suggestions can be deferred when their relative plausibility is unresolved.
- Double elaboration suggestions wait in the queue because a later sentence may supply an explicit slot filler (section 9.1, p. 606).
- Evaluate single suggestions before groups with competing alternatives; evaluate competitors together. The paper avoids exhaustive combinations, which it says would be exponential (section 10, p. 609).
- FAUSTUS is deterministic and does not backtrack after accepting an inference. The paper identifies deeply intertwined alternatives and texts that reverse an apparent inference as limitations.

The agenda's class-specific plausibility, contradiction, and competition criteria must be transcribed from the relevant paper sections before claiming a faithful implementation. A simplified agenda used for a unit test must be labeled as an approximation.

## Minimal implementation acceptance checks

Before introducing learned representations, build hand-authored semantic networks and paths that test:

- each of the five path-half automata accepts valid paths and rejects one-link deviations;
- all six pairings propose exactly the registered class(es), including both classes sharing Elaboration+Filler;
- irrelevant collisions do not produce suggestions;
- marker termination occurs at dead automaton transitions despite unrelated graph edges;
- provenance reconstructs each path half;
- double elaboration is deferred, a later explicit filler can prevent an invented instance, and competing suggestions are evaluated as a group;
- deterministic no-backtracking behavior is explicit and tested.

Use the paper's printed examples and record page/section references for every fixture. These implementation tests establish correspondence to specified mechanics only; they do not establish historical performance, H1, H2, or H3.
