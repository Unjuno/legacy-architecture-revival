"""Partial, explicit-data agenda policies from Norvig (1989) sections 9-10.

This module does not reproduce KODIAK predicates or the original world model.
All semantic validation, specificity, feature matching, recency and focus
inputs must be supplied by the caller; tie and defer behavior is surfaced.
"""
from collections import defaultdict
from copy import deepcopy

DOUBLE = "Double Elaboration"
REFERENTIAL = "Reference Resolution"
VIEWS = {"View Application"}


def _result(item, status, reason):
    return {"id": item["id"], "class": item["class"], "candidate": item.get("candidate"), "status": status, "reason": reason}


def evaluate_agenda(suggestions, *, explicit_fillers=(), sentence_advanced=False):
    """Evaluate candidate records using paper-described ordering/selection.

    Required fields: id, class, decision_key, candidate. Optional fields:
    valid (default True), contradiction (default False), feature_matches,
    recency (lower is newer), focus (higher is more salient), specificity
    (higher is more specific). Returns decisions plus deferred suggestions.

    These procedures capture described rules only; they are not the complete
    FAUSTUS agenda, plausibility model, or KODIAK inference implementation.
    """
    explicit_fillers = set(explicit_fillers)
    pending = [dict(x) for x in suggestions]
    results = []

    # Double elaborations stay queued until a later text segment has had a
    # chance to provide an explicit slot filler.
    ready = []
    for item in pending:
        if item["class"] == DOUBLE and not sentence_advanced:
            results.append(_result(item, "DEFERRED", "wait for possible explicit filler at next sentence"))
        elif item["class"] == DOUBLE:
            if item["decision_key"] in explicit_fillers:
                results.append(_result(item, "REJECTED", "explicit filler makes invented instance unnecessary"))
            elif item.get("contradiction", False) or not item.get("valid", True):
                results.append(_result(item, "REJECTED", "constraint contradiction or failed validation"))
            else:
                # Re-enter normal agenda grouping so a released suggestion
                # cannot bypass competing alternatives for the same decision.
                ready.append(item)
        else:
            ready.append(item)

    groups = defaultdict(list)
    for item in ready:
        groups[item["decision_key"]].append(item)

    # The paper says evaluate singles before suggestions with competing
    # alternatives. Keep insertion order within each tier for auditability.
    singles = [g[0] for g in groups.values() if len(g) == 1]
    competitors = [g for g in groups.values() if len(g) > 1]

    def simple(item):
        if item.get("contradiction", False) or not item.get("valid", True):
            return _result(item, "REJECTED", "constraint contradiction or failed validation")
        if item["class"] in VIEWS and not item.get("rectifies_violation", False):
            return _result(item, "REJECTED", "candidate not marked as rectifying the initiating violation")
        reason = "deferred double elaboration; no explicit filler or contradiction supplied" if item["class"] == DOUBLE else "single valid suggestion"
        return _result(item, "ACCEPTED", reason)

    for item in singles:
        results.append(simple(item))

    for group in competitors:
        valid = [x for x in group if not x.get("contradiction", False) and x.get("valid", True)]
        for x in group:
            if x not in valid:
                results.append(_result(x, "REJECTED", "constraint contradiction or failed validation"))
        if not valid:
            continue
        classes={x["class"] for x in valid}
        if len(classes)>1:
            for x in valid:
                results.append(_result(x,"DEFERRED","remaining competing inference classes require an unmodeled joint comparison"))
            continue
        klass = valid[0]["class"]
        if klass == REFERENTIAL:
            # Lexicographic policy mirrors match-count, then recency, then focus.
            ranked = sorted(valid, key=lambda x:(-x.get("feature_matches",0), x.get("recency",0), -x.get("focus",0)))
            key=lambda x:(x.get("feature_matches",0), -x.get("recency",0), x.get("focus",0))
        elif klass == "View Application":
            # Source rule: a view must rectify the initiating violation before
            # specificity can rank it. The validator is caller-supplied.
            rectifies = [x for x in valid if x.get("rectifies_violation", False)]
            for x in valid:
                if x not in rectifies:
                    results.append(_result(x, "REJECTED", "candidate not marked as rectifying the initiating violation"))
            if not rectifies:
                continue
            ranked = sorted(rectifies, key=lambda x:-x.get("specificity",0))
            key=lambda x:x.get("specificity",0)
            valid = rectifies
        elif klass in {"Concretion", "Relation Concretion", "Elaboration"}:
            # Candidate-specific constraint/entailment rules differ by class;
            # this comparator is intentionally not inferred from pair type.
            for x in valid:
                results.append(_result(x, "DEFERRED", "class-specific candidate comparison is not modeled"))
            continue
        else:
            # No generic winner rule is asserted for unmodeled class competition.
            for x in valid:
                results.append(_result(x, "DEFERRED", "class-specific competition rule not modeled"))
            continue
        best=key(ranked[0]); winners=[x for x in ranked if key(x)==best]
        if len(winners)==1:
            winner=winners[0]
            reason="selected by feature match, recency, then focus" if klass==REFERENTIAL else "selected most-specific view among candidates marked as rectifying the violation"
            results.append(_result(winner,"ACCEPTED",reason))
            for x in valid:
                if x is not winner:results.append(_result(x,"REJECTED","lost candidate selection"))
        else:
            for x in winners:results.append(_result(x,"DEFERRED","unresolved tie; wait for more information"))
            for x in valid:
                if x not in winners:results.append(_result(x,"REJECTED","lower-ranked candidate"))
    return results


def evaluate_agenda_with_state(suggestions, resolve_single, resolve_competition,
                              on_result, *, initial_state=None,
                              explicit_fillers=(), sentence_advanced=False):
    """Evaluate singleton suggestions before competitor groups with state hooks.

    This is a plumbing adapter, not a KODIAK state-transition implementation.
    `resolve_single(item, state_snapshot)` and
    `resolve_competition(group, state_snapshot)` return result rows in the
    same shape as `_result`. `on_result(result, state)` may update caller-owned
    state after each resolution. Resolver callbacks receive deep-copied
    snapshots and cannot mutate internal agenda state through those snapshots.

    Double Elaboration suggestions held for a later sentence or rejected by
    an explicit filler/invalidity are handled by the existing pure agenda
    rules. Their outcomes are reported after singleton and competition
    callbacks, matching the resolution order of ready suggestions. They are
    never sent to the state updater. Newly released double elaborations
    re-enter normal grouping.
    """
    state = {} if initial_state is None else deepcopy(initial_state)
    explicit_fillers = set(explicit_fillers)
    pending = [dict(item) for item in suggestions]
    immediate = []
    ready = []
    for item in pending:
        if item["class"] == DOUBLE and not sentence_advanced:
            immediate.append(_result(item, "DEFERRED", "wait for possible explicit filler at next sentence"))
        elif item["class"] == DOUBLE and item["decision_key"] in explicit_fillers:
            immediate.append(_result(item, "REJECTED", "explicit filler makes invented instance unnecessary"))
        elif item["class"] == DOUBLE and (item.get("contradiction", False) or not item.get("valid", True)):
            immediate.append(_result(item, "REJECTED", "constraint contradiction or failed validation"))
        else:
            ready.append(item)

    groups = defaultdict(list)
    for item in ready:
        groups[item["decision_key"]].append(item)
    singles = [group[0] for group in groups.values() if len(group) == 1]
    competitors = [group for group in groups.values() if len(group) > 1]
    results = []

    def publish(rows):
        for row in rows:
            results.append(row)
            on_result(dict(row), state)

    for item in singles:
        publish(resolve_single(dict(item), deepcopy(state)))
    for group in competitors:
        publish(resolve_competition([dict(item) for item in group], deepcopy(state)))
    results.extend(immediate)
    return results, state


def drain_end_of_text(pending, evaluate_round, on_result, *, initial_state=None,
                      max_rounds=32):
    """Run caller-defined end-of-text agenda rounds with explicit stop status.

    `evaluate_round(batch, state_snapshot)` returns `(results, new_suggestions)`.
    Results marked `DEFERRED` are automatically requeued from their matching
    input rows, even if the callback omitted them from `new_suggestions`.
    Accepted results are passed to `on_result(result, state)`; only that caller
    decides how accepted inferences change state. Suggestions need stable `id`
    fields so an unchanged unresolved batch can stop as `NO_PROGRESS`.

    Stop reasons are `DRAINED`, `NO_PROGRESS`, and `MAX_ROUNDS`. Remaining
    suggestions are always returned. The round cap and cycle rule are safety
    controls, not attributed to Norvig (1989).
    """
    if type(max_rounds) is not int or max_rounds < 0:
        raise ValueError("max_rounds must be a nonnegative integer")
    state = {} if initial_state is None else deepcopy(initial_state)
    queue = [dict(item) for item in pending]
    results = []
    rounds = 0
    while queue and rounds < max_rounds:
        current = queue
        round_results, generated = evaluate_round(current, deepcopy(state))
        rounds += 1
        for row in round_results:
            row = dict(row)
            results.append(row)
            if row.get("status") == "ACCEPTED":
                on_result(dict(row), state)
        current_by_id = {item["id"]: item for item in current}
        next_by_id = {row["id"]: current_by_id[row["id"]]
                      for row in round_results
                      if row.get("status") == "DEFERRED" and row.get("id") in current_by_id}
        # A callback's generated row is a refreshed version of that ID and
        # takes precedence over the stale deferred input row.
        for item in generated:
            next_by_id[item["id"]] = dict(item)
        next_queue = list(next_by_id.values())
        if next_queue and next_queue == current:
            return {"status": "NO_PROGRESS", "rounds": rounds,
                    "results": results, "remaining": next_queue, "state": state}
        queue = next_queue
    if queue:
        return {"status": "MAX_ROUNDS", "rounds": rounds,
                "results": results, "remaining": queue, "state": state}
    return {"status": "DRAINED", "rounds": rounds,
            "results": results, "remaining": [], "state": state}


def partition_segment_suggestions(pending, current_segment, *, end_of_text=False):
    """Partition pending suggestions at an ordinary or terminal text boundary.

    Double Elaboration rows carry caller-supplied integer `created_segment`.
    At an ordinary boundary, rows from the current segment remain held, while
    older rows are released after the next segment has been processed. At end
    of text, all rows are released to terminal agenda evaluation. Other classes
    are always ready. The helper does not evaluate or mutate suggestions.
    """
    if type(current_segment) is not int or current_segment < 0:
        raise ValueError("current_segment must be a nonnegative integer")
    ready, held = [], []
    for raw in pending:
        item = dict(raw)
        if item.get("class") != DOUBLE:
            ready.append(item)
            continue
        created = item.get("created_segment")
        if type(created) is not int or created < 0 or created > current_segment:
            raise ValueError("Double Elaboration needs a valid created_segment no later than current_segment")
        if end_of_text or created < current_segment:
            ready.append(item)
        else:
            held.append(item)
    return {"ready": ready, "held": held}


def evaluate_segment_agenda(pending, new_suggestions, current_segment,
                            resolve_single, resolve_competition, on_result,
                            *, initial_state=None, explicit_fillers=(),
                            end_of_text=False):
    """Partition and evaluate one segment's ready agenda rows.

    Older pending rows and new suggestions are merged by stable ID, with the
    new suggestion replacing a stale pending row of the same ID. Current
    segment Double Elaborations remain pending at ordinary boundaries. Ready
    rows use the state-aware agenda adapter; any `DEFERRED` decision returns
    its full original suggestion row to pending. At end of text, all rows are
    presented once to the resolver and any remaining deferred rows are
    returned for the caller's `drain_end_of_text` policy.
    """
    merged = {}
    for item in pending:
        merged[item["id"]] = dict(item)
    for item in new_suggestions:
        merged[item["id"]] = dict(item)
    partition = partition_segment_suggestions(
        list(merged.values()), current_segment, end_of_text=end_of_text)
    ready = partition["ready"]
    results, state = evaluate_agenda_with_state(
        ready, resolve_single, resolve_competition, on_result,
        initial_state=initial_state, explicit_fillers=explicit_fillers,
        sentence_advanced=True,
    )
    original_by_id = {item["id"]: item for item in ready}
    pending_after = list(partition["held"])
    pending_by_id = {item["id"]: index for index, item in enumerate(pending_after)}
    for row in results:
        if row.get("status") == "DEFERRED" and row.get("id") in original_by_id:
            item = original_by_id[row["id"]]
            if item["id"] in pending_by_id:
                pending_after[pending_by_id[item["id"]]] = item
            else:
                pending_by_id[item["id"]] = len(pending_after)
                pending_after.append(item)
    return {"results": results, "pending": pending_after,
            "state": state, "end_of_text": bool(end_of_text)}
