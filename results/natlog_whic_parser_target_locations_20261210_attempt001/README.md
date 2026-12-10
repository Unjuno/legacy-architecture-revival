# WHiC parser-assisted target-location diagnostic attempt001

Date: 2026-12-10. Status: **PASS_PARSER_TARGET_DIAGNOSTIC_ONLY; NO LABELS USED; NO MODEL FIT; TEST SEALED.**

Under the predeclared exact-surface-then-unique-lemma diagnostic, aggregate location counts reconcile to all train/dev rows remaining after the one pair-group exclusion. Exact unique surface matching reproduces attempt001's eligible counts. Allowing a unique spaCy lemma match increases joint target-location candidates to 15,623 train and 1,684 dev, recovering 4,148 and 467 rows respectively. No sample text, targets, labels or row identifiers are in the output.

| Split | Rows after pair exclusion | Exact unique on both | Unique surface or lemma on both | Recovered by lemma | Remaining unsupported |
|---|---:|---:|---:|---:|---:|
| Train | 15,710 | 11,475 | 15,623 | 4,148 | 87 |
| Dev | 1,698 | 1,217 | 1,684 | 467 | 14 |

The parser found mostly absent surface matches on one side and recovered them through unique lemmas. This does not prove that a lemma match identifies the intended lexical occurrence. The new target-location policy is documented prospectively in [H1 target amendment001](../../../../research/NATLOG_WHIC_H1_TARGET_LOCATION_AMENDMENT_001_20261210.md); using it makes the planned screen exploratory because the choice was informed by train/dev-only aggregate evidence. No test rows were fetched or accessed.

Exact aggregate matrices and environment versions are in `raw_output.json`; its SHA-256 is listed in `SHA256SUMS`.
