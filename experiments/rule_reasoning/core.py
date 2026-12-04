"""Project-authored, deterministic positive-Horn rule reasoning fixtures.

This is a small benchmark scaffold, not a parser or a reproduction of FAUSTUS,
SHRUTI, RuleTaker, or ProofWriter.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
import hashlib
import json
import random
import re
from typing import Iterable


@dataclass(frozen=True, order=True)
class Atom:
    predicate: str
    args: tuple[str, ...]


@dataclass(frozen=True, order=True)
class Rule:
    body: tuple[Atom, ...]
    head: Atom


@dataclass(frozen=True)
class Theory:
    facts: tuple[Atom, ...]
    rules: tuple[Rule, ...]
    query: Atom
    answer: bool
    split: str
    theory_id: str
    surface: str


def instantiate(schemas: Iterable[Rule], entities: Iterable[str]) -> tuple[Rule, ...]:
    """Ground `?x/?y/?z` variables over a finite domain, preserving repeats."""
    domain = tuple(entities)
    grounded = set()
    for rule in schemas:
        variables = sorted({arg for atom in (*rule.body, rule.head) for arg in atom.args if arg.startswith("?")})
        for values in product(domain, repeat=len(variables)):
            env = dict(zip(variables, values))
            def ground_atom(atom: Atom) -> Atom:
                return Atom(atom.predicate, tuple(env.get(arg, arg) for arg in atom.args))
            grounded.add(Rule(tuple(ground_atom(a) for a in rule.body), ground_atom(rule.head)))
    return tuple(sorted(grounded))


def parse_surface_a(text: str) -> tuple[tuple[Atom, ...], tuple[Rule, ...], Atom]:
    """Competent deterministic parser for the complete frozen scaffold grammar."""
    fact_patterns = (
        r"It is known that (\w+) holds for (\w+) and (\w+)\.",
        r"The record states (\w+) has relation (\w+) with (\w+)\.",
        r"We observed the (\w+) link from (\w+) to (\w+)\.",
    )
    rules_split = text.split(" Rules: ", 1)
    if len(rules_split) != 2:
        raise ValueError("missing rule section")
    fact_section, remainder = rules_split
    parsed_facts: list[Atom] = []
    for sentence in re.findall(r"[^.]+\.", fact_section):
        sentence = sentence.strip()
        match = next((re.fullmatch(p, sentence) for p in fact_patterns if re.fullmatch(p, sentence)), None)
        if match is None:
            raise ValueError(f"unrecognized fact: {sentence}")
        p = match.groups()
        if sentence.startswith("It is known"):
            pred, left, right = p
        elif sentence.startswith("The record"):
            left, pred, right = p
        else:
            pred, left, right = p
        parsed_facts.append(Atom(pred, (left, right)))
    if len(parsed_facts) != 4:
        raise ValueError("expected exactly four facts")

    rule_section, query_section = remainder.split(" Query: ", 1)
    rule_matches = []
    for sentence in re.findall(r"[^.]+\.", rule_section):
        sentence = sentence.strip()
        patterns = (
            r"Whenever (\w+) connects X to Y and (\w+) connects Y to Z, then (\w+) connects X to Z\.",
            r"If (\w+)\(X,Y\) and (\w+)\(Y,Z\), infer (\w+)\(X,Z\)\.",
            r"A (\w+)\(X,Z\) relation follows from (\w+)\(X,Y\) together with (\w+)\(Y,Z\)\.",
        )
        found = None
        for i, pattern in enumerate(patterns):
            match = re.fullmatch(pattern, sentence)
            if match:
                values = match.groups()
                if i == 2:
                    head, first, second = values
                else:
                    first, second, head = values
                found = Rule((Atom(first, ("?x", "?y")), Atom(second, ("?y", "?z"))), Atom(head, ("?x", "?z")))
                break
        if found is None:
            raise ValueError(f"unrecognized rule: {sentence}")
        rule_matches.append(found)
    query_match = re.fullmatch(r"Does (\w+)\((\w+),(\w+)\) follow\?", query_section)
    if query_match is None or len(rule_matches) != 2:
        raise ValueError("invalid query or rule count")
    return tuple(parsed_facts), tuple(rule_matches), Atom(query_match.group(1), query_match.groups()[1:])


def closure(facts: Iterable[Atom], rules: Iterable[Rule]) -> frozenset[Atom]:
    """Evaluate positive, function-free, ground Horn rules to fixed point."""
    known = set(facts)
    rules = tuple(rules)
    changed = True
    while changed:
        changed = False
        for rule in rules:
            if all(premise in known for premise in rule.body) and rule.head not in known:
                known.add(rule.head)
                changed = True
    return frozenset(known)


def reference_closure(facts: Iterable[Atom], rules: Iterable[Rule]) -> frozenset[Atom]:
    """Independent bounded enumeration of rule subsets by fixed-point rounds."""
    known = frozenset(facts)
    rules = tuple(rules)
    while True:
        newly_entailed = {
            rule.head for rule in rules
            if all(premise in known for premise in rule.body)
        }
        updated = known | newly_entailed
        if updated == known:
            return known
        known = updated


def _name(rng: random.Random, prefix: str, used: set[str]) -> str:
    while True:
        candidate = f"{prefix}{rng.randrange(10**9):09d}"
        if candidate not in used:
            used.add(candidate)
            return candidate


def _render(theory_id: str, facts: tuple[Atom, ...], rules: tuple[Rule, ...], query: Atom,
            lexicalization: str) -> str:
    """Render compact typed syntax with independent relation-first paraphrases."""
    def atom(a: Atom) -> str:
        return f"{a.predicate}({','.join(a.args)})"

    if lexicalization == "canonical":
        fact_text = "; ".join(atom(a) for a in facts)
        rule_text = "; ".join(f"{','.join(atom(b) for b in r.body)} -> {atom(r.head)}" for r in rules)
        return f"{fact_text} || {rule_text} || ? {atom(query)}"

    # Each split reserves a separate paraphrase family to prevent template
    # leakage. This version is still deliberately restricted synthetic English.
    # Randomized IDs and names prevent memorizing example-to-answer mappings.
    fact_templates = (
        "It is known that {p} holds for {a} and {b}.",
        "The record states {a} has relation {p} with {b}.",
        "We observed the {p} link from {a} to {b}.",
    )
    rule_templates = (
        "Whenever {p1} connects X to Y and {p2} connects Y to Z, then {p3} connects X to Z.",
        "If {p1}(X,Y) and {p2}(Y,Z), infer {p3}(X,Z).",
        "A {p3}(X,Z) relation follows from {p1}(X,Y) together with {p2}(Y,Z).",
    )
    family = {"train": 0, "validation": 1, "test": 2}.get(lexicalization)
    if family is None:
        raise ValueError("lexicalization must be train, validation, or test")
    render_fact = lambda a: fact_templates[family].format(p=a.predicate, a=a.args[0], b=a.args[1])
    rendered_rules = []
    seen_rule_schemas = set()
    for r in rules:
        schema = (tuple(a.predicate for a in r.body), r.head.predicate)
        if schema in seen_rule_schemas:
            continue
        seen_rule_schemas.add(schema)
        if len(r.body) == 2:
            x, y = r.body
            rendered_rules.append(rule_templates[family].format(
                p1=x.predicate, p2=y.predicate, p3=r.head.predicate))
        else:
            raise ValueError("renderer currently supports two-premise schemas")
    fact_part = " ".join(render_fact(a) for a in facts)
    rule_part = " ".join(rendered_rules)
    query_part = f"Does {query.predicate}({query.args[0]},{query.args[1]}) follow?"
    return f"{fact_part} Rules: {rule_part} Query: {query_part}"


def make_theory(seed: int, split: str, theory_index: int, lexicalization: str) -> Theory:
    """Make a graph-shaped chain task with disjoint opaque IDs across splits."""
    rng = random.Random(f"lar-r3-v1:{seed}:{split}:{theory_index}")
    used: set[str] = set()
    id_prefix = {"train": "tr", "validation": "va", "test": "te"}[split]
    entities = tuple(_name(rng, id_prefix, used) for _ in range(5))
    predicates = tuple(_name(rng, "r", used) for _ in range(5))
    facts = tuple(Atom(predicates[i % len(predicates)], (entities[i], entities[i + 1])) for i in range(4))

    # Two-premise transitive composition rules create depth 1..4 proofs.
    rules = (
        Rule((Atom(predicates[0], ("?x", "?y")), Atom(predicates[1], ("?y", "?z"))), Atom(predicates[2], ("?x", "?z"))),
        Rule((Atom(predicates[2], ("?x", "?y")), Atom(predicates[3], ("?y", "?z"))), Atom(predicates[4], ("?x", "?z"))),
    )
    domain = entities
    grounded_rules = instantiate(rules, domain)
    gold_closure = reference_closure(facts, grounded_rules)
    positive = bool(theory_index % 2 == 0)
    if positive:
        query = sorted(gold_closure)[-1]
    else:
        candidates = [Atom(predicates[-1], (x, z)) for x, z in product(domain, repeat=2) if Atom(predicates[-1], (x, z)) not in gold_closure]
        query = candidates[0]
    answer = query in gold_closure
    theory_id = hashlib.sha256(f"{seed}:{split}:{theory_index}".encode()).hexdigest()[:16]
    surface = _render(theory_id, facts, rules, query, split)
    return Theory(facts, grounded_rules, query, answer, split, theory_id, surface)


def manifest(theories: Iterable[Theory]) -> dict:
    rows = []
    for t in theories:
        obj = {
            "theory_id": t.theory_id,
            "split": t.split,
            "surface": t.surface,
            "facts": [[a.predicate, list(a.args)] for a in t.facts],
            "rules": [
                {"body": [[a.predicate, list(a.args)] for a in r.body],
                 "head": [r.head.predicate, list(r.head.args)]}
                for r in t.rules
            ],
            "query": [t.query.predicate, list(t.query.args)],
            "answer": t.answer,
        }
        rows.append(obj)
    return {"schema": "lar-r3-synthetic-positive-horn-v1", "rows": rows}


def main() -> None:
    # Tiny manual smoke output for command-line inspection.
    sample = make_theory(20261204, "train", 0, "train")
    print(json.dumps({"id": sample.theory_id, "surface": sample.surface, "answer": sample.answer}, indent=2))


if __name__ == "__main__":
    main()
