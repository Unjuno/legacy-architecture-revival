# R104 v3 template-overlap audit, attempt 003

Date: 2026-12-08 UTC  
Status: `PASS_NO_EXACT_OR_NEAR_DUPLICATES`; pre-generation lexical gate only.

## H / T / D / C / U

- **H:** The seed/configuration-bearing v3 manifest retains the v2 surface inventory with no normalized exact duplicates and no token-set Jaccard ≥0.85 within R104 or against R18/R19/R63.
- **T:** Rerun the fixed static audit over all 96 fact/rule/query templates using manifest v3 and the same source inventories.
- **D:** Pass iff zero exact duplicates and zero ≥0.85 pairs; no text/data/model scoring.
- **C:** Token-set Jaccard is only a lexical near-duplicate screen; it cannot adjudicate sentence meaning or naturalness.
- **U:** No semantic accuracy, H1/H2/H3, generation, fit, dev, confirmation, or historical-cause result follows.

## Outcome

Pass. Maximum Jaccard is 0.444444 within R104, 0.428571 vs R18, 0.400000 vs R19, and 0.777778 vs R63. There are zero exact duplicates and zero pairs at/above 0.85. The audited manifest SHA-256 is `c81ca8c77c9c59d8b5c0817521cb2cae0e2b404e4886c784ff02e03005a192a8`. Full report and code/source hashes are retained here. No corpus was generated.
