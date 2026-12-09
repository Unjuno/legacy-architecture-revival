# BoardgameQA/Silkie fixture outcome cross-check — attempt 001

Status: **`FAIL_FIXTURE_OUTCOME_CROSSCHECK`; INVALID EXPECTATION/HARNESS; PRESERVED.** No BoardgameQA data were accessed.

The first execution used Silkie commit `d74187b5807e9f7a284e7540cff393e7c12e81f9` on authored theories. It correctly classified `¬bird(t)` as DISPROVED when `bird(t)` was a definite fact; the draft had incorrectly expected UNKNOWN. The initial sensitivity rows also reused baseline expectations instead of registering their variant-specific outcomes, producing two additional apparent failures. Inspection localized these to fixture/harness expectations, not a demonstrated engine defect. Raw [observed.json](observed.json) is retained unchanged.

Attempt002 corrects the negative-query expectation and explicitly sets variant expectations: individual defeat makes F5 UNKNOWN; ambiguity blocking makes F6 PROVED. The corrected run is archived at [attempt 002](../boardgameqa_silkie_fixture_crosscheck_20261209_attempt002/README.md). This remains a related-formalism smoke check, not validation of exact Maher `DL(∂_{||})` semantics or BoardgameQA labels.
