# NatLog provider adapter amendment 003

Date: 2026-12-10. Filed after the attempted amendment002 rerun also failed before any WHiC/FraCaS payload access or WordNet lookup. Attempt002's `ValueError` and empty stdout artifact are retained.

## Registered narrow correction

The amendment002 correction was incomplete: reverse-order pair documents and complementary labels were still generated, while the fit call intentionally used the original N labels. This left 2N features and N labels. Delete the reverse-pair document extension and complementary-label array entirely. Fit exactly one TF-IDF example per registered synthetic WHiC row using the original binary label. This follows amendment001's explicit rule not to infer reverse positives from negatives. Do not alter other features, pairs, seeds or gates.

## H / T / D / C / U

- **H:** With C using exactly N ordered pair examples and N original labels, the data-free provider checks complete.
- **T:** Re-run the same script and registered nine WordNet pairs, synthetic rows/features, and schema checks; preserve both earlier failures. No model weights, WHiC/FraCaS files, WordNet example sentences, or new lexical pairs.
- **D:** Require all nine WordNet outcomes and all synthetic/schema checks to pass; binary fit uses exactly N examples and original N labels. Any failure remains fixed.
- **C:** This still does not show a good TF-IDF design or model quality; C's pair construction and the entire task transfer remain unvalidated.
- **U:** No benchmark data, H1/H2/H3 result, broad coverage, calibration, efficiency or historical-cause evidence.

Overall research objective remains **ACTIVE / NOT COMPLETE**.
