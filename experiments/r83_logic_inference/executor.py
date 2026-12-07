"""Fixed marker-style forward-chaining executor."""

from .semantics import Theory


def derive(theory: Theory) -> frozenset[str]:
    """Propagate active markers through unary and conjunctive rules to a fixed point."""
    active = set(theory.facts)
    changed = True
    while changed:
        changed = False
        for rule in theory.rules:
            if all(atom in active for atom in rule.antecedents) and rule.consequent not in active:
                active.add(rule.consequent)
                changed = True
    return frozenset(active)


def answer(theory: Theory, target: str) -> bool:
    return target in derive(theory)
