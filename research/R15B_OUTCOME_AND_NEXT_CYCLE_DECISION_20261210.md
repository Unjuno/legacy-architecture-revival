# R15b outcome and next-cycle decision (2026-12-10)

Status: **FINITE EVENT-TRANSITION MECHANICS PASS; PROGRAM ACTIVE.** This note closes the R15b cycle only. It does not close the Legacy Architecture Revival objective.

## H / T / D / C / U

- **H:** For a single predicate switch with ordered, conflict-free inputs, a real event-queue implementation can realize the frozen selector/latch/bank/enable transitions and agree with an independently written final-state oracle.
- **T:** Run the six pre-frozen cases in the R15b manifest, compare every event record with the pre-implementation expected trace, independently recompute final state, and hash source/output archives. The initial attempt was preserved after verifier import failure; attempt002 reran the exact manifest with corrected verifier import handling.
- **D:** `PASS_BOUNDED_EVENT_TRANSITIONS`: attempt002 gives 6/6 exact trace matches, 6/6 independent final-state matches, and zero missing/extra/duplicate cases. Cases cover first/second selector mismatch, successful two-slot latch and allocation, duplicate route, next bank/ensemble allocation, and overflow at capacity. SHA-256 checks for the manifest/source and attempt002 archive pass.
- **C:** Six hand-authored cases exercise the same explicit project scheduler and source interpretation represented in the expected traces. This validates only the bounded implementation contract; a pass may reflect the simplifying event schedule and opaque phase IDs.
- **U:** The digital tick schedule and opaque identity phases are project-defined. No numeric phase transform, oscillator waveform, equal-time arbitration, complete circuit, Appendix B node-level replay, natural-language knowledge acquisition, runtime comparison, H1/H2/H3, or historical-cause claim is established.

## Candidate comparison and next work

| Candidate | Current blocker / value | Decision |
|---|---|---|
| FAUSTUS R75 v8 r9 H1 | Closest language-to-structured-relation path; exact-hash independent semantic, trigger/tag and overlap review still absent | Keep primary FAUSTUS direction. Do not generate data before review. |
| Controlled property-inheritance H1/H2/H3 | Fully separated preregistration, synthetic data avoids third-party corpus rights; exact-commit independent source review and integrated temporary production/resource gate still pending | Best complete comparison suite once its source gate clears; no registered worlds yet. |
| Current WHiC→FraCaS Natural Logic | Candidate parked; opened dev is exploratory/weak; test/FraCaS rights, scope and label-policy gates remain | Do not reopen or tune current candidate. |
| SHRUTI R15b | Immediate source-bounded code qualification is complete, but it contains no representation learning or performance lane | Close this mechanics cycle; do not keep extending toy traces unless a new source-grounded unanswered transition is identified. |

The next program-level experiment remains a representation intervention with a fixed lightweight executor. Select the controlled property-inheritance H1 lane only after independent Packet013 review and the full temporary runner/resource gate; if either fails, repair additively and seek exact-source review of the changed target. Keep R75 as the natural-language FAUSTUS line pending its independent worksheets. R15b is not a substitute for either path.

No external review was solicited. The exact pending human input is documented in the review packets. Overall objective remains **ACTIVE / NOT COMPLETE**.
