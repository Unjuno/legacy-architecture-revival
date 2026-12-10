# WHiC train/dev parser-assisted target-location diagnostic amendment003

Date: 2026-12-10. Filed after the preregistered exact whitespace-token audit found 4,716 train/dev rows ineligible (after one pair-group exclusion); the independent 3×3 table shows most failures are a missing exact target token on one side.

## Narrow diagnostic scope

Use only the already bound train/dev rows, after the same cross-partition unordered-pair group removal. With the already pinned spaCy `en_core_web_sm` 3.8.0 model, count target-location statuses for each context using this diagnostic hierarchy: (1) one exact token-text match ⇒ `SURFACE_UNIQUE`; (2) more than one exact token-text match ⇒ `SURFACE_REPEATED`; (3) no exact token match but one token whose lowercase spaCy lemma equals the stored target ⇒ `LEMMA_UNIQUE`; (4) more than one such lemma ⇒ `LEMMA_REPEATED`; (5) otherwise `NONE`. Exact matches take precedence over lemma candidates. Apply no labels and publish only aggregate status counts and joint-pair counts; never print text, target strings or row IDs. Do not fit a model, change the currently frozen exact-match eligibility, or access test.

## H / T / D / C / U

- **H:** A pinned parser may recover some target occurrences that the exact whitespace rule excludes because the word appears in an inflected surface form, without silently selecting among repeated mentions.
- **T:** Run the five-status diagnostic on the remaining train/dev rows only. Independently check that status counts sum to each split's rows after pair-group exclusion and that `SURFACE_UNIQUE` on both sides matches the exact matcher count. Report aggregate joint eligibility under exact-only and exact-or-unique-lemma policies for comparison.
- **D:** `PASS_PARSER_TARGET_DIAGNOSTIC_ONLY` requires source hashes match amendment001, parser/model are exactly version 3.8.0, all counts reconcile, and exact-only totals match attempt001. This result cannot itself switch the registered H1 policy.
- **C:** A parser lemma can be wrong or contextually ambiguous; parser-assisted recovery could add noise, and matches only a single pre-pinned model. It is not an expert annotation of mention identity.
- **U:** No test access, fitting, labels, accuracy, H1/H2/H3, efficiency, or historical-cause claim.

Any future change from exact-only eligibility requires a separate prospective H1 amendment before fitting, based on this aggregate diagnostic and with test still unopened. Overall objective remains **ACTIVE / NOT COMPLETE**.
