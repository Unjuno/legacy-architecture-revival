"""Independent least-fixed-point oracle for the prototype Horn fragment."""

from .semantics import Theory


def least_model(theory: Theory) -> frozenset[str]:
    """Compute closure by synchronous rounds, independently of executor implementation."""
    model = frozenset(theory.facts)
    while True:
        additions = {
            rule.consequent
            for rule in theory.rules
            if set(rule.antecedents).issubset(model)
        }
        expanded = model.union(additions)
        if expanded == model:
            return model
        model = expanded


def oracle_answer(theory: Theory, target: str) -> bool:
    return target in least_model(theory)
