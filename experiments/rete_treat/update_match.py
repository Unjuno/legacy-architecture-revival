"""Small positive-conjunctive matcher prototypes for the R6 update diagnostic."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Fact:
    fid: int
    pred: str
    args: tuple[int, ...]


@dataclass(frozen=True)
class Condition:
    pred: str
    args: tuple[str | int, ...]


@dataclass(frozen=True)
class Rule:
    rid: int
    conditions: tuple[Condition, ...]


@dataclass
class Workload:
    rules: tuple[Rule, ...]
    initial: tuple[Fact, ...]
    events: tuple[tuple[str, Fact], ...]


def unify(cond: Condition, fact: Fact, binding: dict[str, int]) -> dict[str, int] | None:
    if cond.pred != fact.pred or len(cond.args) != len(fact.args):
        return None
    out = dict(binding)
    for term, value in zip(cond.args, fact.args):
        if isinstance(term, int):
            if term != value:
                return None
        elif term in out:
            if out[term] != value:
                return None
        else:
            out[term] = value
    return out


def candidates(index: dict[str, set[int]], facts: dict[int, Fact], cond: Condition) -> Iterable[Fact]:
    return (facts[fid] for fid in sorted(index.get(cond.pred, ())))


def indexed_matches(rule: Rule, facts: dict[int, Fact], index: dict[str, set[int]],
                    anchor: tuple[int, Fact] | None = None) -> tuple[set[tuple[int, ...]], int]:
    out: set[tuple[int, ...]] = set()
    work = 0

    def visit(i: int, binding: dict[str, int], ids: tuple[int, ...]) -> None:
        nonlocal work
        if i == len(rule.conditions):
            out.add(ids)
            return
        cond = rule.conditions[i]
        pool = (anchor[1],) if anchor is not None and anchor[0] == i else candidates(index, facts, cond)
        for fact in pool:
            work += 1
            new_binding = unify(cond, fact, binding)
            if new_binding is not None:
                visit(i + 1, new_binding, ids + (fact.fid,))

    visit(0, {}, ())
    return out, work


def brute_force_oracle(rule: Rule, facts: dict[int, Fact]) -> set[tuple[int, ...]]:
    """Independent gold path: scans all facts at each premise; no predicate index."""
    answers: set[tuple[int, ...]] = set()

    def recurse(k: int, env: dict[str, int], chosen: tuple[int, ...]) -> None:
        if k == len(rule.conditions):
            answers.add(chosen)
            return
        condition = rule.conditions[k]
        for fact_id in sorted(facts):
            fact = facts[fact_id]
            if fact.pred != condition.pred or len(fact.args) != len(condition.args):
                continue
            next_env = dict(env)
            valid = True
            for term, value in zip(condition.args, fact.args):
                if isinstance(term, int):
                    if value != term:
                        valid = False
                        break
                elif term in next_env and next_env[term] != value:
                    valid = False
                    break
                else:
                    next_env[term] = value
            if valid:
                recurse(k + 1, next_env, chosen + (fact_id,))

    recurse(0, {}, ())
    return answers


def oracle_all(rules: tuple[Rule, ...], facts: dict[int, Fact]) -> dict[int, set[tuple[int, ...]]]:
    return {rule.rid: brute_force_oracle(rule, facts) for rule in rules}


class ReTeStyle:
    """Retain every prefix beta memory and incrementally propagate new facts."""
    def __init__(self, rules: tuple[Rule, ...], initial: tuple[Fact, ...]):
        self.rules = rules
        self.facts = {f.fid: f for f in initial}
        self.index: dict[str, set[int]] = defaultdict(set)
        for f in initial:
            self.index[f.pred].add(f.fid)
        self.beta: dict[int, list[set[tuple[int, ...]]]] = {}
        self.conflicts: dict[int, set[tuple[int, ...]]] = {}
        self.work = 0
        for rule in rules:
            layers: list[set[tuple[int, ...]]] = [{()}]
            for cond in rule.conditions:
                nxt: set[tuple[int, ...]] = set()
                for prefix in layers[-1]:
                    env: dict[str, int] = {}
                    for j, fid in enumerate(prefix):
                        env = unify(rule.conditions[j], self.facts[fid], env)  # type: ignore[assignment]
                        if env is None:
                            break
                    if env is None:
                        continue
                    for fact in candidates(self.index, self.facts, cond):
                        self.work += 1
                        if unify(cond, fact, env) is not None:
                            nxt.add(prefix + (fact.fid,))
                layers.append(nxt)
            self.beta[rule.rid] = layers
            self.conflicts[rule.rid] = set(layers[-1])

    def update(self, op: str, fact: Fact) -> None:
        if op == "delete":
            if fact.fid not in self.facts:
                raise ValueError("delete missing fact")
            del self.facts[fact.fid]
            self.index[fact.pred].remove(fact.fid)
            for rule in self.rules:
                layers = self.beta[rule.rid]
                for j in range(1, len(layers)):
                    layers[j] = {token for token in layers[j] if fact.fid not in token}
                self.conflicts[rule.rid] = layers[-1]
            return
        if op != "insert" or fact.fid in self.facts:
            raise ValueError("invalid insert")
        self.facts[fact.fid] = fact
        self.index[fact.pred].add(fact.fid)

        def propagate(rule: Rule, pos: int, token: tuple[int, ...], env: dict[str, int]) -> None:
            layers = self.beta[rule.rid]
            layer = layers[pos + 1]
            if token in layer:
                return
            layer.add(token)
            if pos + 1 == len(rule.conditions):
                self.conflicts[rule.rid].add(token)
                return
            next_cond = rule.conditions[pos + 1]
            for nxt in candidates(self.index, self.facts, next_cond):
                self.work += 1
                new_env = unify(next_cond, nxt, env)
                if new_env is not None:
                    propagate(rule, pos + 1, token + (nxt.fid,), new_env)

        for rule in self.rules:
            for pos, cond in enumerate(rule.conditions):
                if cond.pred != fact.pred:
                    continue
                for prefix in tuple(self.beta[rule.rid][pos]):
                    env: dict[str, int] = {}
                    for j, fid in enumerate(prefix):
                        merged = unify(rule.conditions[j], self.facts[fid], env)
                        if merged is None:
                            break
                        env = merged
                    else:
                        self.work += 1
                        new_env = unify(cond, fact, env)
                        if new_env is not None:
                            propagate(rule, pos, prefix + (fact.fid,), new_env)

    def result(self) -> dict[int, set[tuple[int, ...]]]:
        return {rid: set(tokens) for rid, tokens in self.conflicts.items()}

    def stored_tuples(self) -> int:
        return sum(len(layer) for layers in self.beta.values() for layer in layers[1:]) + sum(map(len, self.conflicts.values()))


class TreatStyle:
    """Retain conflicts, but no prefix tokens; insertions probe anchored rule joins."""
    def __init__(self, rules: tuple[Rule, ...], initial: tuple[Fact, ...]):
        self.rules = rules
        self.facts = {f.fid: f for f in initial}
        self.index: dict[str, set[int]] = defaultdict(set)
        for f in initial:
            self.index[f.pred].add(f.fid)
        self.conflicts: dict[int, set[tuple[int, ...]]] = {}
        self.work = 0
        for rule in rules:
            matches, count = indexed_matches(rule, self.facts, self.index)
            self.conflicts[rule.rid] = matches
            self.work += count

    def update(self, op: str, fact: Fact) -> None:
        if op == "delete":
            if fact.fid not in self.facts:
                raise ValueError("delete missing fact")
            del self.facts[fact.fid]
            self.index[fact.pred].remove(fact.fid)
            for rid in self.conflicts:
                self.conflicts[rid] = {token for token in self.conflicts[rid] if fact.fid not in token}
            return
        if op != "insert" or fact.fid in self.facts:
            raise ValueError("invalid insert")
        self.facts[fact.fid] = fact
        self.index[fact.pred].add(fact.fid)
        for rule in self.rules:
            for pos, cond in enumerate(rule.conditions):
                if cond.pred == fact.pred:
                    matches, count = indexed_matches(rule, self.facts, self.index, anchor=(pos, fact))
                    self.work += count
                    self.conflicts[rule.rid].update(matches)

    def result(self) -> dict[int, set[tuple[int, ...]]]:
        return {rid: set(tokens) for rid, tokens in self.conflicts.items()}

    def stored_tuples(self) -> int:
        return sum(map(len, self.conflicts.values()))


class RecomputeStyle:
    """Retain only working memory; fully re-run indexed joins after every update."""
    def __init__(self, rules: tuple[Rule, ...], initial: tuple[Fact, ...]):
        self.rules = rules
        self.facts = {f.fid: f for f in initial}
        self.index: dict[str, set[int]] = defaultdict(set)
        for f in initial:
            self.index[f.pred].add(f.fid)
        self.work = 0

    def update(self, op: str, fact: Fact) -> None:
        if op == "delete":
            del self.facts[fact.fid]
            self.index[fact.pred].remove(fact.fid)
        elif op == "insert" and fact.fid not in self.facts:
            self.facts[fact.fid] = fact
            self.index[fact.pred].add(fact.fid)
        else:
            raise ValueError("invalid update")

    def result(self) -> dict[int, set[tuple[int, ...]]]:
        result = {}
        for rule in self.rules:
            matches, count = indexed_matches(rule, self.facts, self.index)
            result[rule.rid] = matches
            self.work += count
        return result

    def stored_tuples(self) -> int:
        return 0


def make_workload(seed: int, n_rules: int = 16, n_initial: int = 120, n_events: int = 60,
                  n_preds: int = 8, n_entities: int = 32) -> Workload:
    import random
    rng = random.Random(seed)
    rules = []
    for rid in range(n_rules):
        start = rid % n_preds
        conditions = []
        for j in range(3):
            pred = f"p{(start + j) % n_preds}"
            conditions.append(Condition(pred, (f"x{j}", f"x{j+1}")))
        rules.append(Rule(rid, tuple(conditions)))
    universe = [Fact(fid, f"p{pred}", (a, b))
                for fid, (pred, a, b) in enumerate(( (p,a,b) for p in range(n_preds)
                    for a in range(n_entities) for b in range(n_entities) ))]
    rng.shuffle(universe)
    initial = tuple(universe[:n_initial])
    by_id = {f.fid: f for f in universe}
    remaining = universe[n_initial:]
    live = {f.fid for f in initial}
    events = []
    for k in range(n_events):
        if k % 2 == 0 and remaining:
            fact = remaining.pop()
            live.add(fact.fid)
            events.append(("insert", fact))
        else:
            fact_id = rng.choice(sorted(live))
            fact = by_id[fact_id]
            live.remove(fact_id)
            events.append(("delete", fact))
    return Workload(tuple(rules), initial, tuple(events))
