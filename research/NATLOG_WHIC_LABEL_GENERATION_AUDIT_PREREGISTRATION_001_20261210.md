# WHiC label-generation audit preregistration001

Date: 2026-12-10. Status: **RETROSPECTIVE EXPLORATORY DIAGNOSTIC; TRAIN/DEV ALREADY ACCESSED; TEST SEALED.** This audit does not change the frozen models, thresholds, exclusions or H1 development result.

## Source-grounded questions

The primary paper (Vyas & Carpuat, 2017, DOI 10.18653/v1/S17-1004) §2.1 defines label 1 as left contextual word meaning entails right contextual word meaning. §2.3 generates positives from WordNet hypernym synset links and corresponding example sentences, negative Step 3 by permuting positive-example hypernym contexts/words, and negative Step 4 by flipping a positive example. The paper reports 5,239 positives, 12,303 Step-3 negatives and 5,239 Step-4 negatives. The released TSV contains only the binary label and no generation-origin field; repository code does not expose the generator.

## H / T / D / C / U

- **H:** In the pinned train/dev payload, a measurable subset of label-0 examples can be identified as exact Step-4-style flips by finding a label-1 row whose ordered contexts and targets are exactly reversed. Label-0 class metrics may differ across this subset and the remainder.
- **T:** Use only pinned train/dev source bytes already held outside Git. Remove all cross-split unordered target-pair keys. Apply the frozen parser locator and common noun/noun eligibility rule used by the preceding fit. Classify a zero row as `EXACT_REVERSED_POSITIVE_COUNTERPART` only when an eligible label-1 row in the same split has exact `(context_left,target_left,context_right,target_right)` equal to the zero row's exact swapped quadruple. All other zero rows are `NO_EXACT_COUNTERPART_FOUND`; do not infer Step-3 origin. Report counts and fixed B/C seed-7301 confusion metrics by subset. Never emit row content, targets, indices or hashes keyed to payload rows.
- **D:** Diagnostic passes only if source hashes and eligible counts match the registered fit, each dev row receives exactly one diagnostic class, all per-subset confusion totals reconcile to the frozen prediction file, and an independent aggregate replay agrees. No scientific pass criterion.
- **C:** Exact reversed counterparts can arise by accidental duplication, while generated Step-4 examples might be absent from the split or removed by pair group exclusion/POS filtering. Thus this is a conservative proxy, not complete source-origin recovery. `NO_EXACT_COUNTERPART_FOUND` mixes Step-3, missing Step-4 counterparts and other cases.
- **U:** No test behavior, human label validity, independent gold, exact generator reproduction, training-origin stratum effect, or historical failure cause.

All output is aggregate-only in Git; source rows and row-level prediction files remain outside Git. Overall research remains ACTIVE / NOT COMPLETE.
