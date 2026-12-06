# R75 frame-instance slot and membership source audit

Date: 2026-12-06. This is a source-semantics note for the pre-data R75 topology; it is not a review of the candidate's English templates and does not change the locked registry or open the data gate.

## Question

Amendment 005 notes that the graph entity `frame_f` is both an S-edge source and an I-edge source. Is this role reuse inconsistent with Norvig's Table 1 semantics?

## Primary-source evidence

Norvig defines `X-S-R` as “every X has at least 1 R relation,” `X-I-Y` as “X is an element of the class Y,” and `R-F-Y` as the value of relation R being Y (Table 1, printed p. 595; source PDF SHA-256 `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`). In the text-to-KODIAK example “Bill had a bicycle,” the internal representation on printed p. 588 is:

```text
HAVING.1 (t HAVING) (haver = PERSON.1) (had = BICYCLE.1)
```

The article explains that the internal form refers to individual concepts and is made more specific than the parser representation by relation classification/constraint inferences. Thus the particular event individual `HAVING.1` has type `HAVING` and has named relation fillers in the same representation. Table 2's Filler path is `origin-F^- -S^- -I-D* -collision` (printed p. 599); it is designed to propagate from an actual filler through its relation and slot-bearing concept to that concept's class hierarchy.

## Adjudication for R75's topology

The S-plus-I role combination is source-consistent **provided `frame_f` denotes a particular frame/event instance**, rather than a class node. Its S edge says the instance has the named slot; its I edge says the instance belongs to `class_f`. The D path then generalizes that class membership to `target_a`. The combination is not an ontological contradiction in the source model: the `HAVING.1` example explicitly combines individual-instance status, type membership, and slot fillers.

This clarifies the intended reading of amendment 005, but it is not evidence that any R75 sentence entails its assigned edge, nor that the overall 25-edge synthetic topology is natural or representative. The packet's independent reviewer should inspect whether the reviewed wording consistently describes a particular instance. The 140 row-level human decisions remain mandatory; no corpus rows or labels may be generated until the independent review and all other registered checks pass.

## Reproduction

The quoted source passages were checked in the author-hosted Norvig (1989) PDF already downloaded and source-hashed for the [bibliography and limits audit](NORVIG_1989_BIBLIOGRAPHY_AND_LIMITS_AUDIT.md). Extracted layout text is temporary local research material and is not distributed. Relevant locations are Table 1 (printed p. 595), the `HAVING.1` internal representation (printed p. 588), and the Filler path (Table 2, printed p. 599).
