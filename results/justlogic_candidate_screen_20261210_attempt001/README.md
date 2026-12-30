# JustLogic source-only candidate screen — attempt 001

**Decision: `PARK_AS_NONPRIMARY; NO_PAYLOAD`.** This was a metadata and primary-source screen only. No JustLogic CSV, generated test set, example row, model response, or GenericsKB sentence was fetched or read. No repository source code was cloned or executed. No dataset was scored and no H1/H2/H3 outcome was produced.

## Findings

- JustLogic has a useful formal audit structure: seven propositional argument forms, three-way open-world labels, nested proof trees, and an author-reported exhaustive truth-table audit over 7,000 instances. It is not first-order, quantified, defeasible, or discourse reasoning.
- Proof size is not sequential chain depth: the authors report 58.8% of examples have a longest chain shorter than proof size and only 21/1,000 proof-size-7 items are seven-step chains.
- The authors report a 79.6% test-set shortcut based on the fact that True/False query statements appear in premises while Uncertain queries come from outside the argument. They also acknowledge that the public generator itself can be targeted.
- The pinned author repo README says the test is not openly released. Its metadata-only tree includes `train_dataset.csv`, `validate_dataset.csv`, and `very_hard_dataset.csv`, but does not identify which file is the declared test. No file bytes were requested.
- Repository metadata and its root LICENSE say MIT, but the dataset uses GenericsKB-Best sentences. First-party GenericsKB material describes multiple corpus sources plus WordNet, ConceptNet, and Aristo TupleKB-derived items. The upstream terms are not mapped per component here; no rights conclusion is made.
- The project already has a failed narrow FLDx2 propositional coverage screen (R59), a failed safe-Horn slice coverage gate (R60), and a parked propositional proof-structure candidate (R96). JustLogic adds language variation and explicit certificates but does not presently justify reopening that line.

## Reproduction and scope

This screen is reproducible from the cited paper v3, author README/license/tree metadata at commit `a8b1be3d6e4821435024665a66d655a5b88ff262`, and official GenericsKB/Aristo-TupleKB source pages. [`source_metadata.json`](source_metadata.json) preserves the repository/tree identity and dataset file metadata only; the author repository tree had 59 entries. Metadata for the three `dataset/` files included sizes and Git blob IDs only; no blobs were downloaded. `SHA256SUMS` fingerprints this result archive. All score and shortcut figures above are attributed to the paper and are not local measurements.

Search discovery used four Exa workstreams: three initial angles with 10 requested results each and one provenance follow-up with 8 requested results (38 result slots total). Selected source pages were then fetched for validation. Search hits alone were not treated as evidence.

Overall program remains **ACTIVE / NOT COMPLETE**. See [the candidate screen](../../research/JUSTLOGIC_CANDIDATE_SCREEN_20261210.md).
