# R107 prototype property path-length diagnostic — attempt 002

**Status:** `QUARANTINED_PROTOTYPE_STREAM_DIAGNOSTIC`. This inspects path-length components from 307xxx IDs; it is not independent of a future dataset using those IDs.

## H / T / D / C / U

- **H:** The parity density assignment does not materially skew per-property D* path lengths over the candidate prototype schedule.
- **T:** Replay per-property path lengths for all 1,500 prototype slots, grouped by density, split, and cluster.
- **D:** Sparse/dense means: Elaboration 4.933/5.046; Ref 2.021/2.011; Filler 3.992/4.049; View 4.969/4.949; Constraint 2.977/3.012. Descriptive only; no inferential test.
- **C:** Equal path means do not imply equal relation identity, collision labels after noise, or task difficulty.
- **U:** The 307xxx namespace is quarantined. No production seed schedule is active.

Reproduce only to audit history with `python scripts/check_r107_density_property_composition.py`.
