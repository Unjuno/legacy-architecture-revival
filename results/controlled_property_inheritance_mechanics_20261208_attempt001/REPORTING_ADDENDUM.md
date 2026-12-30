# Reporting addendum — attempt 001

The captured runner JSON contains a stale generic entry in `next_gates` saying to freeze and commit the generator/auditor/mechanics runner. In fact, all three scripts were frozen and committed at `e130f44` before the smoke ran. The measured PASS and fixture counts are unchanged; the stale text does not affect the mechanics result. The actual next gates are pinned model download/hash verification, data-free CPU load/inference profiling, then a pre-data budget amendment and fit/scorer freeze.
