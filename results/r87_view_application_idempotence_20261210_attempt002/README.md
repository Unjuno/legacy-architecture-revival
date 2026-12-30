# R87 idempotent facts and view identity, attempt 002

Status: **PASS_IDEMPOTENT_VIEW_IDENTITY** under amendment 002's narrow project-defined contract. Attempt001's 16 mismatches remain a registered `FAIL_MECHANICS`; this result does not revise it or validate the 384-case family.

## Freeze and reproduction

Amendment 002 was committed at `c5b3a558df07065711ab43df1243489726de10fd`. The set-of-triples normalization and target-level view deduplication implementation plus focused runner were committed at `d172ac20126593f97b384cff47c5bee0ddc5790d`, before this diagnostic ran.

```bash
python scripts/check_r87_view_identity_diagnostic.py
```

The runner records all five input cases, hashes, path candidates, final decisions and environment in `report.json`; `inputs.json` preserves the exact facts and sidecars. The current R87 11-case mechanics verifier was also rerun as a regression check and passed (18 report entries including diagnostics); its exact output is `regression_report.json`.

## Results

- Five registered cases, four unique canonical graph hashes.
- Repeating the exact `Bad -V-> Shared` triple leaves the canonical graph hash, candidate paths and final decision unchanged.
- Two distinct V sources (`BadLeaf -V-> Shared`, `Bad -V-> Shared`) retain both path witnesses and produce one target-level result, `ACCEPT [Shared]`.
- Reversed V has no candidate path; the no-violation control returns `NO_VIOLATION`.
- All path sets and decisions agree with the previously frozen direct regex-path/type-lattice oracle.

## Interpretation and limits

The result supports only set-valued fact normalization and target-concept deduplication for the project's finite typed-graph mechanics. These are now explicit prototype design choices; they are not attributed to KODIAK and do not establish BoardgameQA semantics. No language data, model, H1/H2/H3, efficiency, or historical-cause claim was produced. Independent semantic review remains necessary before R98 language evaluation. Overall research goal ACTIVE / NOT COMPLETE.
