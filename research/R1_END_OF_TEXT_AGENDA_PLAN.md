# R1 end-of-text pending-agenda drain (registered before verification)

Status: **COMPLETED — QUEUE-CONTROL MECHANICS PASS**. Queue-control mechanics only; no KODIAK semantics or H1/H2/H3 result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §2 Step 6, printed p. 576. At end of text, remaining suggestions may be evaluated to see if they lead to more inferences. The paper does not define an executable termination policy for arbitrary deferred candidates.

## H/T/D/C/U

- **H:** A bounded queue driver can evaluate pending terminal suggestions in rounds and enqueue caller-generated follow-up suggestions, while stopping explicitly when the queue empties, no progress is made, or a fixed round limit is reached.
- **T:** Fixture round 1 returns an accepted result and one new suggestion; round 2 evaluates the new suggestion and returns no further candidates. Check order and accepted-state visibility. Additional fixtures return no generated candidates, return the same unresolved pending candidate, or generate candidates indefinitely; verify explicit stop reasons and no silent drop.
- **D:** PASS if finite cascade runs to empty, accepted facts are visible next round, repeated unresolved work stops as `NO_PROGRESS`, and runaway generation stops at configured `MAX_ROUNDS`; all remaining candidates are returned. FAIL otherwise.
- **C:** Evaluator and fact update callbacks are caller fixtures. The round cap and no-progress condition are safe engineering controls, not source-specified FAUSTUS termination rules.
- **U:** Does not define which deferred suggestions should be retried, agenda carryover semantics, KODIAK matching, true convergence, or real inference quality/performance.

## Frozen procedure

Add a generic `drain_end_of_text` controller. Callback receives a batch and immutable state snapshot, returning result rows and newly generated suggestion rows. Accepted results update caller state; new suggestions enter the next round. Repeated no-progress work and configured maximum rounds produce explicit stop statuses and retain remaining candidates. Do not change normal per-segment agenda behavior. Run the focused fixture plus existing agenda/state/segment verifiers.

## Result (2026-12-03)

Implemented as `drain_end_of_text` in `experiments/faustus_minimal/agenda.py`; fixtures: `scripts/verify_faustus_end_of_text.py`. A finite two-round cascade drains and the second callback observes the first accepted fact. Empty queues drain at zero rounds. Repeated unresolved IDs stop as `NO_PROGRESS` with candidates retained. An endless sequence stops as `MAX_ROUNDS` with the final queued item retained. Rejected outputs do not update fact state. **PASS** for generic queue mechanics only.

The no-progress rule and configurable round cap are implementation safety controls, not source-transcribed termination rules. No callback semantics, KODIAK agenda behavior, or inference quality is established.

### Deferred-row loss audit

Review against the source's “remaining on the agenda” wording found that the first drain version could return `DRAINED` when a resolver emitted a `DEFERRED` result but omitted that candidate from `new_suggestions`. This could silently drop pending work. The driver now automatically requeues deferred rows by their stable IDs, merges them with generated suggestions, and deduplicates by ID. A regression fixture verifies deferred-only callbacks end as `NO_PROGRESS` with the original candidate retained. The unlimited-generation fixture returns rejected rows while creating novel IDs, so it independently exercises the `MAX_ROUNDS` guard. All end-of-text fixtures pass after the correction.

A further review found that ID-only progress comparison could mistake a refreshed candidate for an unchanged one, and that stale deferred data could win over a generated update with the same ID. The queue now gives generated rows precedence by stable ID and compares full row contents for the no-progress condition. A fixture updates revision data under the same ID and verifies that the refreshed row is processed in the next round.

## Resume procedure

Audit the original behavior for deferral/retry eligibility, end-of-input treatment of each inference class, and agenda items that can generate further inferences. Replace generic callback policies only when supported by a primary-source rule or explicitly labeled approximation. Report all items left at the safety limit.
