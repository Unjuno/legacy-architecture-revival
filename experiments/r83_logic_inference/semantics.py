"""Minimal typed representation for positive Horn reasoning."""

from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Rule:
    antecedents: tuple[str, ...]
    consequent: str

    def __post_init__(self):
        if len(self.antecedents) not in (1, 2):
            raise ValueError("R83 prototype supports one or two antecedents")
        if any(not x for x in self.antecedents) or not self.consequent:
            raise ValueError("atoms must be non-empty strings")
        if len(set(self.antecedents)) != len(self.antecedents):
            raise ValueError("duplicate antecedents are not supported")


@dataclass(frozen=True)
class Theory:
    facts: frozenset[str]
    rules: tuple[Rule, ...]

    def __post_init__(self):
        if any(not atom for atom in self.facts):
            raise ValueError("facts must be non-empty strings")
        known = set(self.facts)
        for rule in self.rules:
            known.update(rule.antecedents)
            known.add(rule.consequent)


@dataclass(frozen=True)
class Query:
    target: str

    def __post_init__(self):
        if not self.target:
            raise ValueError("query target must be non-empty")
