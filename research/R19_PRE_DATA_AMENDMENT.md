# R19 pre-data implementation amendment

Recorded 2026-12-05, after plan commit `f7ea2cc1b8aef829675d0fdaef3d9c3ab291e8d8` and before any R19 data generation, model fitting, or evaluation.

The initially registered F-family examples 3 and 7 mentioned the filler before the slot (`{b} ... {a}`), which conflicted with the plan's convention that the supplied ordered spans always carry the primitive relation's source then destination. They are replaced by:

- F family 3: `{a} stores the content object {b}.`
- F family 7: `{a} holds filler {b} in its value position.`

The replacement preserves the intended source-slot-to-filler edge and prevents text/span orientation disagreement. No other template, label, split, threshold, candidate, query rule, or statistical criterion changed. The original registration and this correction remain in history. The corrected plan was committed before implementation or generated inputs.

## Second pre-data correction: old cue string overlap

The first machine audit of the frozen 64 sentence table detected exact old-R1 phrase overlap in F family 2 (`is populated with`) and identity family 6 (`is coreferential with`). Both are replaced in the plan with phrases that are not in the R1 cue bank or R18 sentence templates:

- F family 2: `{a} has the actual payload object {b}.`
- `=` family 6: `{a} and {b} resolve to a single referential identity.`

This correction was made before R19 input generation, model fitting, or evaluation. It changes no label, argument order, split, candidate, threshold, or decision rule. The machine audit is rerun after this amendment; its result is preserved in the manifest.

## Third pre-data clarification: validation query set

The original plan specified the confirmatory graph seed/count but did not make the validation query set's size explicit. Before implementation/data, validation is fixed at five examples per class × path-shape stratum for each of graph seeds `[591,592,593]` (405 total). The confirmatory test remains ten examples per class × path-shape stratum for each of `[601,602,603,604,605]` (1,350 total). No candidate, threshold, test criterion, or test data changed.

## Fourth pre-data clarification: bootstrap hierarchy

The confirmatory H1 plan's term “hierarchical paired bootstrap” is made executable before code/data: 10,000 replicates with RNG seed `20261205`; resample classifier seed, then graph seed cluster, then query examples within each `(class, prefix-D, suffix-D, graph-seed)` stratum; compute the pooled paired B−A accuracy difference per replicate and the percentile 95% interval. The threshold and conclusion rule do not change.

## Fifth pre-data clarification: all-label evaluation coverage

Code review before any R19 data revealed that the FAUSTUS Double-Elaboration query generator uses only a subset of the eight primitive link types. Computing relation macro-F1 from query-graph edges alone would assign unsupported-label zeros and would not test all eight extraction labels. The already registered 800 validation relation sentences (100 per label, family 6) are therefore the validation all-label relation metric set. After the validation gate passes, test generation also emits 800 new standalone relation-label items (100 per label, family 7; fresh entity tokens) used only for the eight-label test relation metric, not compiled into graph queries. H1's B-vs-A macro-F1 condition is explicitly computed on this standalone set; target-candidate accuracy remains computed on the 1,350 fresh graph queries. No threshold or query label changed.
