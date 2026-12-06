# R75 source-scope audit: collision proposals versus accepted inferences

Status: **SOURCE AUDIT / PRE-DATA SCOPE CLARIFICATION REQUIRED** (2026-12-06). No R75 corpus data or model outputs exist.

## Primary-source check

Source: Peter Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620, publisher DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4); Crossref also returns the same article metadata for DOI `10.1016/0364-0213(89)90024-4`. The author-hosted PDF at https://www.norvig.com/marker-passing.pdf was retrieved on 2026-12-06; SHA-256 `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`. Text extraction used `pdftotext -layout`. The prior venue/page-range string “*Artificial Intelligence* 41(1), 55–67” was incorrect; see the [bibliography and limits audit](NORVIG_1989_BIBLIOGRAPHY_AND_LIMITS_AUDIT.md).

The source separates at least two operations relevant here, and Table 3 adds a second distinction:

1. Section 8.2, printed p. 601, describes the finite-state marker recognizer. An accepting state registers a path property at a concept and checks whether the other registered path properties form a useful collision. The section explicitly presents this as the efficient way to find path-shaped collisions.
2. Section 2, printed pp. 574–575, says the marker algorithm finds direct connections and **suggests** corresponding inferences; a separate suggestion-evaluation mechanism selects a plausible, noncontradictory subset. Section 9, beginning on printed p. 603, describes agenda entries that can succeed and build new representations, fail, or defer. Section 8.3, printed pp. 601–603, describes antipromiscuity restrictions that suppress selected candidate inferences.
3. Table 3, printed p. 600, lists both **Concretion** and **Relation Concretion** for the same Elaboration/Filler path-half pairing. The repository collision proposer likewise emits both suggestion-class names for the same path-pair collision. The R75 relational oracle intentionally returns the common target intersection and does not distinguish which of these two suggestion classes would be accepted.

Thus a pair of markers satisfying the Table 2 path halves and Table 3 pairing is evidence of a candidate collision compatible with both Concretion and Relation Concretion. By itself, it does not establish which suggestion class is appropriate, that FAUSTUS accepted either suggestion, that either was plausible, or that it was the right interpretation of a natural-language story. “Concretion inference accuracy” is too broad a name for an exact Table 3 collision-membership label.

## Consequence for R75

The current R75 plan does correctly scope its mechanism as a partial nine-state recognizer and collision proposer. The fixed query asks whether marker paths collide at a designated target, but its suffix “as Concretion?” suggests a class distinction that the path pair alone cannot make. The registered endpoint must explicitly treat that phrase as legacy shorthand for the shared Elaboration/Filler collision target, or the query grammar and oracle must be revised before new candidate text is evaluated. The primary H1 can then be interpreted narrowly as text-to-edge extraction followed by candidate-collision detection. It must not be reported as accepted-inference accuracy, natural-language reasoning accuracy, or a reconstruction of FAUSTUS.

This is not evidence that the path recognizer is deficient. It is a measurement-boundary issue. The planned H1 comparison may still test whether an improved representation helps a fixed classical execution mechanism on its source-defined proposal stage. A broader claim about FAUSTUS inference quality would need a separate, source-grounded agenda/evaluation mechanism, conflict and plausibility criteria, and additional experiments.

## Required pre-data action

Before any new candidate is frozen or any R75 rows are generated, register a scope clarification that:

- names the primary endpoint “Table 3 candidate-collision target accuracy” (or equivalent), rather than unqualified Concretion accuracy;
- defines positives strictly by independent matching of the two registered path halves at the same target under distinct origin markers;
- records that this path pairing has two Table 3 suggestion-class names and that R75 does not distinguish or rank them;
- states how the fixed query's “as Concretion?” suffix is interpreted, or replaces it before candidate freeze without changing the registered query-parse gate;
- states that O checks the path recognizer/collision proposer against the independent relational oracle, not accepted-inference quality;
- keeps natural-language entailment of each primitive edge as a separate semantic-review gate;
- keeps claims about suggestion ranking, agenda acceptance, contradiction resolution, anti-promiscuity, and full FAUSTUS outside this H1 study.

This clarification does not change sample totals or numeric H1 thresholds. It should be committed as a pre-data amendment before the next candidate text is evaluated. Do not retroactively relabel any experiment: no R75 data have been generated. H2 and H3 remain `NOT_RUN`; the overall research objective remains **ACTIVE**.

## Reproduction

```bash
curl -L --fail https://www.norvig.com/marker-passing.pdf -o /tmp/norvig-marker-passing.pdf
sha256sum /tmp/norvig-marker-passing.pdf
pdftotext -layout /tmp/norvig-marker-passing.pdf /tmp/norvig-marker-passing.txt
```
