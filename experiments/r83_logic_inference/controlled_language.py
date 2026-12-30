"""Small explicit renderer and baseline parser; not the future registered grammar."""

import re

from .semantics import Query, Rule

ATOM = r"[a-z][a-z0-9_]*"
_UNARY = re.compile(rf"^If ({ATOM}) holds, then ({ATOM}) follows\.$")
_UNARY_ALT = re.compile(rf"^Whenever ({ATOM}) is true, ({ATOM}) must be true\.$")
_BINARY = re.compile(rf"^The combination of ({ATOM}) and ({ATOM}) entails ({ATOM})\.$")
_FACT = re.compile(rf"^It is given that ({ATOM}) holds\.$")
_QUERY = re.compile(rf"^Can we conclude ({ATOM})\?$")


def render_rule(rule: Rule, style: str = "canonical") -> str:
    if len(rule.antecedents) == 1:
        a = rule.antecedents[0]
        if style == "canonical":
            return f"If {a} holds, then {rule.consequent} follows."
        if style == "alternate":
            return f"Whenever {a} is true, {rule.consequent} must be true."
    if len(rule.antecedents) == 2 and style == "canonical":
        a, b = rule.antecedents
        return f"The combination of {a} and {b} entails {rule.consequent}."
    raise ValueError("unsupported rule/style combination")


def render_fact(atom: str) -> str:
    return f"It is given that {atom} holds."


def render_query(query: Query) -> str:
    return f"Can we conclude {query.target}?"


def parse_rule(text: str) -> Rule:
    for pattern in (_UNARY, _UNARY_ALT):
        match = pattern.fullmatch(text)
        if match:
            return Rule((match.group(1),), match.group(2))
    match = _BINARY.fullmatch(text)
    if match:
        return Rule((match.group(1), match.group(2)), match.group(3))
    raise ValueError(f"unrecognized rule: {text!r}")


def parse_fact(text: str) -> str:
    match = _FACT.fullmatch(text)
    if not match:
        raise ValueError(f"unrecognized fact: {text!r}")
    return match.group(1)


def parse_query(text: str) -> Query:
    match = _QUERY.fullmatch(text)
    if not match:
        raise ValueError(f"unrecognized query: {text!r}")
    return Query(match.group(1))
