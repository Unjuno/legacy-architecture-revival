# R107 primary-source transcription audit 001

**Status:** internal source audit; not an independent review, preregistration, or semantic validation. No R107 data were generated.

## Primary source inspected

Peter Norvig, “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620 (1989). DOI: [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4); author-hosted primary PDF: [norvig.com/marker-passing.pdf](https://www.norvig.com/marker-passing.pdf). The retrieved PDF's SHA-256 on 2026-12-08 was `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`. I visually inspected the printed pp. 599–600 (PDF pages 31–32) and cross-checked extracted text.

## Transcription comparison

- **Table 2, printed p. 599:** Five path halves match the current `PATTERNS` / `REGEX_PATHS` transcription: Elaboration `origin-I-D*-S-C-D*-collision`; Ref `origin-I-D*-collision`; Filler `origin-F⁻¹-S⁻¹-I-D*-collision`; View `origin-I-D*-V-D*-C⁻¹-collision`; Constraint `origin-I-D*-S-collision`. Table footnotes define `*` as indefinite repetition and `-1` as traversal of an inverse link. Current code's boolean inverse flag is therefore consistent for Filler's F and S and View's C; the other listed traversals are forward.
- **Table 3, printed p. 600:** Pairings match `TABLE3` and the partial executor's `COLLISIONS`: Elaboration+Elaboration→Double Elaboration; Elaboration+Ref→Elaboration; Ref+Ref→Reference Resolution; Constraint+View→View Application; Elaboration+Filler→Concretion and Relation Concretion. The table has six named inference classes but five distinct path-pair types because the last pair yields two classes.
- **Interpretation boundary, pp. 599–600 and §8.1:** The source calls these “interesting collisions” that *suggest* an inference; all other collisions are ignored. The inference classes are part of the theory but their evaluation/acceptance is later. Norvig explicitly says collision suggestions may be rejected or deferred during agenda evaluation (§8.2 and §§9–10). Thus R107's class bits are **candidate collision proposals under the path/table transcription**, not semantic truth labels for accepted inferences. The experiment cannot validate full FAUSTUS/KODIAK reasoning or replace an agenda/world-model oracle.
- **Source-stated historical motivation, p. 599:** The paper describes many collisions as spurious and gives an approximate useful-collision proportion based partly on personal communication and FAUSTUS experience. This is a historically reported motivation, not a modern measured baseline and not used as a quantitative R107 prior or outcome.

## Consequence for R107

The current Table-2/Table-3 constants agree with the inspected primary tables. This removes a transcription ambiguity for this narrow fragment. It does **not** establish that the fragment is a faithful model of full FAUSTUS, that the collision classes are semantically accepted answers, that the synthetic graph distribution is representative, or that historical failure was caused by representation quality. A trained graph model could be compared against marker candidate generation on this fixed finite operation, but any result must be described as a supplied-structure collision-proposal comparison.

R107 should keep its independent path implementation and Table-3 expansion, but label them as an algorithmically independent implementation of the **same source transcription**, not an independent semantic gold standard. Before registration, an independent reviewer should check both this source mapping and the exact clean code commit. The review remains outstanding. Overall goal stays **ACTIVE / NOT COMPLETE**.
