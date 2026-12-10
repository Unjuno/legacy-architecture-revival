# Partial agenda policy

`agenda.py` captures a narrow, caller-parameterized subset of Norvig (1989), §§9–10. It models suggestion outcomes (`ACCEPTED`, `REJECTED`, `DEFERRED`) without pretending to implement the KODIAK world model.

Implemented rules:

- Double Elaboration waits until a later sentence opportunity; an explicit filler for its decision key rejects the invented mediating instance.
- Single suggestions are evaluated before groups of competing alternatives.
- Reference candidates rank by feature/relation match count, then recency, then focus. Unresolved ties defer.
- View candidates must first be marked by the caller as rectifying the initiating violation; specificity then ranks remaining candidates and unresolved ties defer.
- Competing Elaboration, Concretion, and Relation Concretion candidates defer. Their class-specific constraint and candidate-comparison procedures are not sufficiently reconstructed to justify a generic specificity rule.
- Caller-supplied contradiction or invalidity rejects a candidate.

All `valid`, `contradiction`, `rectifies_violation`, feature match, recency, focus and specificity values are external inputs. Their extraction and the original KODIAK constraints are not implemented. The agenda module is a partial operationalization of reported criteria, not a full reproduction.

The repair precondition applies to singleton View Application candidates as well as competing groups. The built-in agenda wiring fixture checks rejection of a non-repairing singleton, acceptance of a marked singleton, and filtering of a non-repairing view before specificity ranks a competition. This corrects a prior singleton-path omission; see the [dated correction archive](../../results/faustus_agenda_singleton_view_guard_20261206_r1/README.md).

Run focused fixtures with:

```bash
python scripts/verify_faustus_agenda.py
```

A shared decision key groups competing suggestions even if they carry different inference-class labels. If the prototype has no explicit joint comparison rule for a mixed-class group, it defers every member instead of accepting them independently. This conservative behavior is an implementation safeguard; it is not a claim about a specific undocumented FAUSTUS rule.

Source-motivated decision-key fixtures use typed caller IDs: `("reference", reference_id)` groups candidates stored for the same reference (Norvig §9.2, p. 607), and `("relation-slot", target_id, slot_id)` groups alternative fillers of one slot (Norvig §9.1, pp. 604–605). The key encoding is a local normalized schema, not the original KODIAK identity format. Deriving reference, target, and slot identities from text/world-model structures remains unimplemented.

A released Double Elaboration now re-enters normal decision-key grouping after explicit-filler and contradiction checks. It cannot bypass competing suggestions by being accepted during the release step; if multiple such suggestions compete and no explicit Double Elaboration ranking rule is encoded, they remain deferred.

Within a competing group, caller-marked contradictions/invalid candidates are rejected before the remaining candidates are classified as same-class or mixed-class competition. A fixture ensures an invalid candidate cannot force otherwise comparable valid candidates into unnecessary deferral.

`evaluate_agenda_with_state` is an optional callback adapter for §10's singles-first information-availability contract. Resolver callbacks receive deep-copied caller state; a result callback may update state after each decision; competing groups are resolved only after all singletons. The adapter does not define which inference classes should assert persistent KODIAK facts. Its purpose and current mechanics-only evidence are recorded in [`../../research/R1_AGENDA_STATE_UPDATE_PLAN.md`](../../research/R1_AGENDA_STATE_UPDATE_PLAN.md).

`candidate_filter.py` is the preceding optional possibility filter: caller-labeled impossibilities can be dropped before agenda input; possible and unknown suggestions remain available for stricter checks. This reflects the three-stage filter described by Norvig (§10, p. 612; §11, pp. 613–614) only at the interface level. It does not implement KODIAK's hierarchy disjointness or consistency checks.

The mechanics-only `fact_store.py` applies accepted caller-ID facts idempotently and delegates contradiction checks to a separate caller predicate. This reflects the source's distinction between accepted inferences, redundant Double Elaboration suggestions, and full agenda contradiction checking, but does not reconstruct KODIAK identity or consistency semantics. See [`../../research/R1_ACCEPTED_FACT_STORE_PLAN.md`](../../research/R1_ACCEPTED_FACT_STORE_PLAN.md).

`double_elaboration_is_redundant` is a separate two-component predicate: it returns true only when both supplied component fact IDs are already adopted, matching the running-story example (Norvig 1989, pp. 576–577). The caller still decides whether to reject or retain the suggestion; automatic semantic identity matching is not implemented.

`drain_end_of_text` provides a callback-driven queue controller for the source's Step 6 description. It accepts generated suggestions in later rounds and exposes accepted state; `NO_PROGRESS` and `MAX_ROUNDS` are local safety stops, not Norvig rules. Run `python scripts/verify_faustus_end_of_text.py`; limits are in [`../../research/R1_END_OF_TEXT_AGENDA_PLAN.md`](../../research/R1_END_OF_TEXT_AGENDA_PLAN.md).

Rows returned as `DEFERRED` are automatically requeued by stable ID even if a callback omits them from its generated list. An unchanged deferred batch is returned as `NO_PROGRESS`; it is never silently treated as drained.

If a callback emits a refreshed row with the same ID, that row replaces stale deferred input and is processed as progress when its content changed. Stable IDs must identify the same logical suggestion; callbacks should change IDs when creating distinct suggestions.

`partition_segment_suggestions` uses caller `created_segment` metadata to hold current-segment Double Elaborations until a later segment, then releases them; terminal mode releases all pending rows. It only partitions queues and does not evaluate candidates. See [`../../research/R1_SEGMENT_AGENDA_BOUNDARY_PLAN.md`](../../research/R1_SEGMENT_AGENDA_BOUNDARY_PLAN.md).

`evaluate_segment_agenda` connects that partition to `evaluate_agenda_with_state`: new suggestions refresh pending rows by stable ID, ready rows are evaluated, and full rows for any `DEFERRED` outcomes return as pending. Terminal pending rows are exposed to the caller rather than discarded; the Step 6 resolver is still external.

Adapter rows are returned in resolver callback order: ready singletons, competition groups, then Double Elaboration items held/rejected by the sentence/filler gate. Those gated rows do not reach the state update callback. Fixture parity with `evaluate_agenda` is limited to mirrored, declared partial outcomes; callback semantic behavior remains caller-owned. See [`../../research/R1_AGENDA_STATE_PARITY_PLAN.md`](../../research/R1_AGENDA_STATE_PARITY_PLAN.md).
