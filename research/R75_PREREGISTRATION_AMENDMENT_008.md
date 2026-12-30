# R75 preregistration amendment 008 — explicit independent reviewer role

Date: 2026-12-07. This amendment aligns the machine-checked reviewer-role label with the independent-human requirement in the R75 semantic review packet. It does not change the reviewed templates, task data, sample sizes, hypotheses, or H1 thresholds.

For every template whose semantic `review.decision` is `APPROVED`, the frozen registry verifier requires `review.reviewer_role` to contain both `independent` and `human` (case-insensitive), in addition to the review date and rationale. This is a declaration check only: it does not establish that the reviewer is actually independent. The signed review record must continue to state reviewer identity, affiliation/role, date, and conflict statement, and the repository maintainer must confirm it is external to the candidate authorship. The verifier's source binding must include this amendment.

No self-declared role, code check, or model-generated annotation substitutes for independent human judgment. If the reviewer is not independent or declares a relevant conflict, the review cannot open the freeze gate. No data generation is authorized by this amendment.
