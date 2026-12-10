# R1 state-aware agenda parity and ordering audit (registered before verification)

Status: **COMPLETED — API PARITY/ORDER MECHANICS PASS**. API parity/order mechanics only; no semantic or H1/H2/H3 result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §§9.1 and 10, printed pp. 606 and 612.

## H/T/D/C/U

- **H:** For inputs whose per-class resolver behavior is identical, the state-aware adapter returns the same result status per suggestion as the pure agenda API; callback invocation order is singleton resolution, then competition groups, then reporting of pre-group deferred/rejected Double Elaboration rows. Only accepted outcomes are offered to the state updater.
- **T:** Compare statuses from `evaluate_agenda` and `evaluate_agenda_with_state` for single valid/invalid items, same-class competitive references, mixed-class competitors, and Double Elaboration in pre-advance, explicit-filler, and released cases. Record callback order and state updates; ensure rejected/deferred items never become facts. Ensure output order in the adapter reflects resolution/callback order, not a different early append order.
- **D:** PASS if statuses agree for comparable resolver choices, callbacks execute in the documented order, output order matches callback execution order, and only accepted results reach `on_result`; otherwise FAIL with fixture counterexample. No semantic accuracy or runtime threshold.
- **C:** The callback resolver can choose different outcomes than the built-in agenda; parity is only assessed when callbacks intentionally mirror its declared partial rules. No inference is made about full FAUSTUS correctness.
- **U:** Does not test KODIAK state assertions, all class rules, or real semantic decisions.

## Frozen procedure

Keep the existing pure API unchanged. Adjust only the adapter's sequencing/row publication if it fails. For released Double Elaborations, allow the caller resolver to decide as singleton/competition after the later-sentence gate. For held/rejected Double Elaborations, report those decisions after normal ready-group processing, in the order their gates are resolved; do not feed them to the state updater. Run the agenda, state, wiring, and pipeline verifiers.

## Result (2026-12-03)

The adapter now appends callback results in callback execution order and appends held/rejected Double Elaboration gate results afterward. `scripts/verify_faustus_agenda_state.py` checks: pure-agenda status parity on a fixture mirrored by the injected callbacks; singleton-before-competition callbacks; output row order equal to callback order for ready groups; held Double Elaboration excluded from state updates; rejected/deferred rows excluded from fact state; and deep-copy isolation of resolver snapshots. All registered conditions passed. No claim is made about semantic callback choices or KODIAK parity.

## Resume procedure

For any newly added callback adapter behavior, define parity fixtures against `evaluate_agenda` wherever both APIs claim the same partial rule. Keep unresolved classes explicit and defer migration of existing callers until an actual KODIAK-compatible state model is available.
