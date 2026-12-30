# R104 template-overlap audit, attempt 001

Date: 2026-12-08 UTC  
Status: `HOLD_REVIEW_REQUIRED`; no data generated.

## H / T / D / C / U

- **H:** R104 v1 contains no exact duplicates and no template pair has token-set Jaccard ≥0.85 against R18/R19/R63 or within v1.
- **T:** Normalize placeholders and text per the frozen R104 audit rule, then compare all 96 templates to the source inventories and each other.
- **D:** PASS only with zero exact duplicates and zero pairs ≥0.85.
- **C:** Token overlap is only a lexical warning, not a semantic-equivalence test.
- **U:** Does not test truth conditions, naturalness, or task performance.

## Outcome

**Gate did not pass.** No exact duplicates were found, but one cross-R63 pair exceeded threshold: R104 `fact_templates.derived_from[15]` vs R63 `fact_templates.derived_from[0]`, Jaccard 0.8571428571. Within R104 maximum was 0.444444; vs R18 0.428571; vs R19 0.4. The full machine report and source hashes are retained in `report.json` and `SHA256SUMS`. No R104 text rows, generated examples, models, or scores were produced. Amendment 001 records the prospective wording correction and v2 audit.
