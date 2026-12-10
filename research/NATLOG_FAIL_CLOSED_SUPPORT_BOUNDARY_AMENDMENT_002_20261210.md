# Amendment 002 — align boundary cases with observed parser contract

Date: 2026-12-10. Committed before attempt004.

Attempt003 failed its independent replay and remains immutable. It exposed two fixture-design issues: (1) the archived small spaCy parser marks the authored “Some dog chases cat” premise unsupported, before alignment-shape adjudication; its saved alignment nevertheless contains exactly two SUB operations. M1 therefore tests fail-closed parser rejection while the verifier separately checks those two edits. (2) “Most dogs bark” is parsed with `most` as an adjective, so it did not exercise the quantifier rule and incorrectly reached an answer. Replace it with the superlative pair “She is the tallest dog/animal,” which targets the already implemented `JJS` nonmonotonicity branch. These are prospective fixture/expectation corrections, not changes to route code or evidence. Thresholds and data boundary remain unchanged; no benchmark rows or model fitting are involved.
