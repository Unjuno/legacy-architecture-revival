# R107 prototype density/ID arithmetic — attempt 002

**Status:** prototype arithmetic only; no records or labels. The `307xxx` IDs used here are quarantined diagnostics, not future registered seeds.

## H / T / D / C / U

- **H:** The parity rule allocates unique IDs and 250 sparse/250 dense slots per split over the candidate prototype range.
- **T:** Enumerate all 1,500 split/seed/index slots; check generator/auditor agreement, density rejection, and default fail-closed validation.
- **D:** Mechanics pass: 1,500 unique prototype IDs; each split has 250 slots per density; prototype IDs are rejected by normal auditor validation without the explicit prototype flag. Generator remains disabled.
- **C:** Arithmetic does not validate statistical suitability or future production IDs.
- **U:** The 307xxx namespace is quarantined after stream inspection; no production range is active.

Reproduce with `python scripts/check_r107_density_id_allocation.py`. This is not a registration or data generation result.
