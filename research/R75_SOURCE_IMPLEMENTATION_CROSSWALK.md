# R75 Norvig source-to-runtime crosswalk

Reviewed 2026-12-06 against Norvig (1989), *Marker Passing as a Weak Method for Text Inferencing*, *Cognitive Science* 13(4), 569–620, publisher DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4) (with the alternate DOI record `10.1016/0364-0213(89)90024-4`). The source-to-implementation reading below uses Table 1 (printed p. 595), Tables 2–3 (printed pp. 599–600), Figure 8 and §8.2 (printed p. 601), as transcribed in the repository's `experiments/faustus_minimal/marker_states.py`. This is a bounded source-implementation crosswalk, not a claim to reconstruct all of FAUSTUS/KODIAK. See the [bibliography and limits audit](NORVIG_1989_BIBLIOGRAPHY_AND_LIMITS_AUDIT.md) for the source-stated parser, search, coherence, and mechanism limits.

## Source link meanings and R75 use

| Primitive | Norvig Table 1 form and meaning | Partial implementation path use | R75 decision |
|---|---|---|---|
| `I` | `X-I-Y`: X is an element of class Y | starts Ref, Elaboration, and Filler halves | Include |
| `D` | `X-D-Y`: class X is a subclass of Y; path may repeat zero or more times | loop in Ref/Elaboration/Filler halves | Include |
| `S` | `X-S-R`: every X has at least one R relation | Elaboration and Constraint halves; inverse in Filler half | Include |
| `C` | `R-C-Y`: every filler of relation R is a Y | Elaboration/View half and inverse Constraint use | Include |
| `F` | `R-F-Y`: value of relation R is Y | inverse start of Filler half; required with Elaboration for Concretion | Include |
| `V` | view link | View Application path only | Exclude; R75 will not evaluate View Application |
| `=` | coreferential/same-referent link | absent from the registered Table-2 automaton and Table-3 collision set in this repository implementation | Exclude; not needed for the chosen target class |
| `#` | non-coreferential/different-referent link | absent from the registered Table-2 automaton and Table-3 collision set in this repository implementation | Exclude; not needed for the chosen target class |

R75 focuses on distinguishing `C` (a slot/type admissibility constraint) from `F` (an actual filler/value edge), a distinction implicated by R19's validation confusion, and on `I` versus `D` (instance membership versus subclass ordering). R19's viewed examples, labels, and model outputs are not reused. The confusions are not relabeled as identity/non-identity: `=` and `#` are outside this runtime fragment.

## Fixed mechanism pathway

The transcribed automaton recognizes these relevant path halves:

- Elaboration: `I D* S C D*`.
- Filler: `F^- S^- I D*`.
- Table 3 pairs Elaboration with Filler to propose Concretion and Relation Concretion.

R75 will exercise those two half types and the Concretion pairing only. Its primary graph query is whether a designated target has both a valid Elaboration half and a valid Filler half under disjoint origin markers. Negative controls must include (i) one correct half but no other half at target; (ii) both half labels at different targets; (iii) near-miss path with a wrong `C`/`F`, `I`/`D`, direction, or slot edge; and (iv) graph cycles/distractor branches. The independent oracle must implement regular path matching and collision pairing separately from the marker-state engine.

## Semantic limits and audit risks

1. Norvig's relation names are embedded in KODIAK's ontology and commonsense examples; a generated sentence benchmark operationalizes a subset and does not supply independent human interpretation.
2. Primitive edge extraction is not enough to reproduce KODIAK's class-specific agenda semantics, anti-promiscuity filters, adopted-fact checking, or text-segment handling. Those are explicitly out of scope.
3. `C` and `F` overlap in everyday descriptions of slot values. R75 semantic templates must make admissibility versus actual value truth conditions explicit without giving a unique keyword to the label; reviewers must inspect minimal contrasts before generation.
4. Direction is part of every typed edge. Both forward and inverse traversals must be balanced and independently verified.
5. The benchmark may be too easy for a parser or too small/narrow for the pretrained model. The frozen development gate must be allowed to fail, and failure means no confirmation split is generated.

## Primary source record

- Norvig, Peter (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620. Publisher DOI: [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4); alternate DOI metadata record: [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4).
- Author-hosted PDF checked 2026-12-06 at https://www.norvig.com/marker-passing.pdf; downloaded local source SHA-256 `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`. `pdftotext -layout` confirmed the printed page references below; the PDF itself is not redistributed here.
- Relevant exact locations for this bounded crosswalk: Table 1, printed p. 595 (including the `X-I-Y`, `X-D-Y`, `X-S-R`, `R-C-Y`, and `R-F-Y` notation); Table 2, printed p. 599 (path halves); Table 3, printed p. 600 (collisions/classes); Figure 8 and §8.2, printed p. 601 (combined recognizer/collision pairing).
- The implementation uses the repository transcription at `experiments/faustus_minimal/marker_states.py`; the crosswalk is rechecked against that code by the R75 pre-data audit. Any source-code mismatch blocks R75 data generation.
