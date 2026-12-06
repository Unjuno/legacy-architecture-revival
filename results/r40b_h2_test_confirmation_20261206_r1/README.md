# R40b H2 test confirmation

Status: **PREREGISTERED; IMPLEMENTATION/ENVIRONMENT PREFLIGHT IN PROGRESS; TEST MEMBER NOT READ OR HASHED.** R40b is an H2-only confirmation using the official bAbI Task 3 test member and the frozen R40 teacher D and event-student C artifacts. R40 validation is closed and is not reused. H1 and H3 will not be retested in this cycle.

R40b asks whether C retains D's exact-answer accuracy within 1 percentage point and delivers at least 2× full-path speed while reducing model bytes and isolated peak RSS, with C loading no spaCy or attention stack. Scoring is permitted only after source code, verifier, analysis, synthetic fixtures and the test member SHA/size manifest are committed. The member has not been opened; the hash manifest does not yet exist.

The R40 frozen environment was reconstructed using the exact pinned Python lock and official spaCy model wheel. The original R40 tree check failed because its stored model digest includes path-dependent `__pycache__` bytecode; R40b uses the pinned wheel SHA plus the canonical model tree hash excluding bytecode. Details and the unchanged R40 result are in [source amendment](../../research/R40B_SOURCE_AMENDMENT_001.md) and [preflight record](environment_preflight.json).

Synthetic-only worker and analysis fixtures pass. They verify that C returns `kitchen` without loading spaCy/Torch/Transformers while D returns the same answer with spaCy, that future facts are excluded, and that the paired bootstrap and H2 gate reproduce a known synthetic result. These are implementation checks, not benchmark evidence. See [preregistration](../../research/R40B_H2_TEST_CONFIRMATION_PREREGISTRATION.md) and [execution guide](../../research/R40B_EXECUTION.md). The overall research goal remains **ACTIVE**.
