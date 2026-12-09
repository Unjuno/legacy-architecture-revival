"""Small ground-only reference closures for Maher et al. DL(partial_parallel).

This is a transparent research prototype, not a production reasoner. It accepts
only already-ground rules; quantifier grounding belongs to a separate adapter.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal as RuleKind

Kind = RuleKind["strict", "defeasible", "defeater"]


@dataclass(frozen=True, order=True)
class Literal:
    predicate: str
    args: tuple[str, ...] = ()
    negated: bool = False

    def complement(self) -> "Literal":
        return Literal(self.predicate, self.args, not self.negated)

    def __str__(self) -> str:
        sign = "¬" if self.negated else ""
        if not self.args:
            return sign + self.predicate
        return f"{sign}{self.predicate}({','.join(self.args)})"


@dataclass(frozen=True)
class Rule:
    rule_id: str
    body: tuple[Literal, ...]
    head: Literal
    kind: Kind = "defeasible"


@dataclass(frozen=True)
class Theory:
    facts: frozenset[Literal]
    rules: tuple[Rule, ...]
    # Each pair (superior, inferior) represents superior > inferior.
    superiority: frozenset[tuple[str, str]] = frozenset()


@dataclass(frozen=True)
class Closures:
    delta: frozenset[Literal]
    lambda_support: frozenset[Literal]
    defeasible: frozenset[Literal]
    iterations: tuple[int, int, int]


def _check(theory: Theory) -> None:
    ids = [r.rule_id for r in theory.rules]
    if len(ids) != len(set(ids)):
        raise ValueError("rule ids must be unique")
    if any(r.kind not in ("strict", "defeasible", "defeater") for r in theory.rules):
        raise ValueError("unsupported rule kind")
    all_literals = set(theory.facts)
    for rule in theory.rules:
        all_literals.add(rule.head)
        all_literals.update(rule.body)
    if any(arg.startswith("?") for lit in all_literals for arg in lit.args):
        raise ValueError("oracle accepts ground literals only")
    known = set(ids)
    for superior, inferior in theory.superiority:
        if superior not in known or inferior not in known:
            raise ValueError("superiority refers to an unknown rule id")
        if superior == inferior:
            raise ValueError("a rule cannot be superior to itself")
    # The primary formalism requires an acyclic superiority relation.
    outgoing: dict[str, set[str]] = {rule_id: set() for rule_id in known}
    for superior, inferior in theory.superiority:
        outgoing[superior].add(inferior)
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            raise ValueError("superiority relation must be acyclic")
        if node in visited:
            return
        visiting.add(node)
        for child in outgoing[node]:
            visit(child)
        visiting.remove(node)
        visited.add(node)

    for rule_id in known:
        visit(rule_id)


def _least_fixed_point(seed: set[Literal], step) -> tuple[set[Literal], int]:
    closure = set(seed)
    iterations = 0
    while True:
        iterations += 1
        additions = step(closure) - closure
        if not additions:
            return closure, iterations
        closure.update(additions)


def compute_closures(theory: Theory) -> Closures:
    """Compute positive Δ, λ, and ∂|| closures for a finite ground theory.

    Rules use classical complement pairs. Defeaters can challenge an opposing
    conclusion but never appear among candidate rules for deriving a head.
    The ∂|| opposing-rule condition uses the precomputed λ closure; successful
    superiority checks can be supplied by different pro rules (team defeat).
    """
    _check(theory)
    strict = tuple(r for r in theory.rules if r.kind == "strict")
    rsd = tuple(r for r in theory.rules if r.kind in ("strict", "defeasible"))

    def delta_step(current: set[Literal]) -> set[Literal]:
        return {
            rule.head for rule in strict
            if all(lit in current for lit in rule.body)
        }

    delta, delta_iterations = _least_fixed_point(set(theory.facts), delta_step)

    def lambda_step(current: set[Literal]) -> set[Literal]:
        out: set[Literal] = set()
        for rule in rsd:
            if (all(lit in current for lit in rule.body)
                    and rule.head.complement() not in delta):
                out.add(rule.head)
        return out

    lambda_support, lambda_iterations = _least_fixed_point(set(delta), lambda_step)
    by_head: dict[Literal, list[Rule]] = {}
    for rule in theory.rules:
        by_head.setdefault(rule.head, []).append(rule)
    pro_by_head: dict[Literal, list[Rule]] = {}
    for rule in rsd:
        pro_by_head.setdefault(rule.head, []).append(rule)

    def defeasible_step(current: set[Literal]) -> set[Literal]:
        out: set[Literal] = set()
        for rule in rsd:
            head = rule.head
            if not all(lit in current for lit in rule.body):
                continue
            if head.complement() in delta:
                continue
            opponents = by_head.get(head.complement(), ())
            defeated_all = True
            for opponent in opponents:
                # An opponent whose body lacks λ support cannot challenge.
                if any(lit not in lambda_support for lit in opponent.body):
                    continue
                # Under team defeat, a different applicable pro rule may
                # defeat each opposing rule.
                if not any(
                    all(lit in current for lit in pro.body)
                    and (pro.rule_id, opponent.rule_id) in theory.superiority
                    for pro in pro_by_head.get(head, ())
                ):
                    defeated_all = False
                    break
            if defeated_all:
                out.add(head)
        return out

    defeasible, defeasible_iterations = _least_fixed_point(set(delta), defeasible_step)
    return Closures(
        delta=frozenset(delta),
        lambda_support=frozenset(lambda_support),
        defeasible=frozenset(defeasible),
        iterations=(delta_iterations, lambda_iterations, defeasible_iterations),
    )


def classify(query: Literal, closure: frozenset[Literal]) -> str:
    if query in closure:
        return "PROVED"
    if query.complement() in closure:
        return "DISPROVED"
    return "UNKNOWN"
