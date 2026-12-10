# WHiC train/dev target occurrence diagnostic amendment002

Date: 2026-12-10. Filed after integrity attempt001 found 4,235/15,716 train and 481/1,704 dev rows ineligible under the frozen unique-token rule.

## Narrow diagnostic scope

For the same pinned train/dev files already authorized in amendment001, and after removing the one cross-partition pair group by the same frozen key, count each left and right target's exact whitespace-token occurrence bucket (`0`, `1`, `2+`). Publish only the 3×3 aggregate table per split and counts of rows with each failure pattern. Do not print/store target strings, contexts, labels, or row IDs; do not fetch test; do not alter eligibility, normalize tokens, fit, or make predictions. The diagnostic only explains the previously reported aggregate exclusion.

## H / T / D / C / U

- **H:** The strict target exclusion count is reproducible from exact left/right token occurrence frequencies, with no dependence on labels or post-hoc string normalization.
- **T:** Re-read only the pinned train/dev files and emit the aggregate 3×3 occurrence matrix per split after removing the already registered overlapping pair group. Independently verify matrix totals equal the remaining row count and its `left=1,right=1` cell equals the previously archived common eligibility count.
- **D:** Pass if source hashes match amendment001, matrix categories sum exactly to remaining rows, and the 1×1 cell matches the prior eligible count.
- **C:** This characterizes only exact whitespace matching; it does not identify causes such as punctuation, tokenization, word-form mismatch, or repeated but same-sense uses without inspecting examples (which is prohibited here).
- **U:** No model, test access, changes to row policy, H1/H2/H3 accuracy, coverage generalization, or historical-cause claim.

Overall objective remains **ACTIVE / NOT COMPLETE**.
