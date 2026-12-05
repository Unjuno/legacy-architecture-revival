# R19 pre-data implementation amendment

Recorded 2026-12-05, after plan commit `f7ea2cc1b8aef829675d0fdaef3d9c3ab291e8d8` and before any R19 data generation, model fitting, or evaluation.

The initially registered F-family examples 3 and 7 mentioned the filler before the slot (`{b} ... {a}`), which conflicted with the plan's convention that the supplied ordered spans always carry the primitive relation's source then destination. They are replaced by:

- F family 3: `{a} stores the content object {b}.`
- F family 7: `{a} holds filler {b} in its value position.`

The replacement preserves the intended source-slot-to-filler edge and prevents text/span orientation disagreement. No other template, label, split, threshold, candidate, query rule, or statistical criterion changed. The original registration and this correction remain in history. The corrected plan was committed before implementation or generated inputs.
