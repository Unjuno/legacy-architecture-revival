"""Strict prototype parser for QUITE-like typed records (mechanics only)."""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

IDENT = re.compile(r"[a-z][a-z0-9_]*\Z")
PROB = re.compile(r"(?:0\.[0-9]{3}|1\.000)\Z")


def _identifier(value: str) -> str:
    if not IDENT.fullmatch(value):
        raise ValueError("invalid identifier")
    return value


def _probability(value: str) -> Decimal:
    if not PROB.fullmatch(value):
        raise ValueError("probability must be canonical with three decimals")
    return Decimal(value)


def _literal(value: str) -> dict:
    negated = value.startswith("not ")
    text = value[4:] if negated else value
    if text.count("=") != 1:
        raise ValueError("literal must be [not ]variable=value")
    variable, state = text.split("=", 1)
    return {"negated": negated, "variable": _identifier(variable), "state": _identifier(state)}


def _literals(value: str) -> list[dict]:
    if value == "none":
        return []
    # The canonical list separator is comma with no following whitespace.
    values = value.split(",")
    if any(not item or item != item.strip() for item in values):
        raise ValueError("noncanonical literal list")
    parsed = [_literal(item) for item in values]
    keys = [(x["negated"], x["variable"], x["state"]) for x in parsed]
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate literal")
    return parsed


def parse_record(text: str) -> dict:
    if not isinstance(text, str) or "\n" in text or "\r" in text:
        raise ValueError("one-line string required")
    fields = text.split("; ")
    if any(";" in field for field in fields):
        raise ValueError("noncanonical field separator")
    if not fields or not fields[0].startswith("type:"):
        raise ValueError("record type required")
    kind = fields[0][5:]
    if kind == "rule":
        if len(fields) != 4 or not fields[1].startswith("p:") or not fields[2].startswith("head:") or not fields[3].startswith("body:"):
            raise ValueError("rule requires p, head, body in canonical order")
        p = _probability(fields[1][2:])
        head = _literal(fields[2][5:])
        if head["negated"]:
            raise ValueError("rule head cannot be negated")
        return {"type": "rule", "p": p, "head": head, "body": _literals(fields[3][5:])}
    if kind == "ad":
        if len(fields) != 4 or not fields[1].startswith("body:") or not fields[2].startswith("outcomes:") or not fields[3].startswith("residual:"):
            raise ValueError("AD requires body, outcomes, residual in canonical order")
        body = _literals(fields[1][5:])
        residual = _probability(fields[3][9:])
        outcomes = []
        for item in fields[2][9:].split(","):
            if item.count("@") != 1:
                raise ValueError("AD outcome must be literal@probability")
            literal_text, prob_text = item.split("@")
            literal = _literal(literal_text)
            if literal["negated"]:
                raise ValueError("AD outcomes cannot be negated")
            outcomes.append({"literal": literal, "p": _probability(prob_text)})
        if len(outcomes) < 2:
            raise ValueError("AD requires at least two outcomes")
        variables = {x["literal"]["variable"] for x in outcomes}
        states = [x["literal"]["state"] for x in outcomes]
        if len(variables) != 1 or len(set(states)) != len(states):
            raise ValueError("AD outcomes must be distinct states of one variable")
        mass = sum((x["p"] for x in outcomes), residual)
        if mass != Decimal("1.000"):
            raise ValueError("AD outcomes plus explicit residual must sum to one")
        return {"type": "ad", "body": body, "outcomes": outcomes, "residual": residual}
    if kind == "qe":
        if len(fields) != 3 or not fields[1].startswith("evidence:") or not fields[2].startswith("query:"):
            raise ValueError("QE requires evidence and query in canonical order")
        evidence = _literals(fields[1][9:])
        query = _literal(fields[2][6:])
        return {"type": "qe", "evidence": evidence, "query": query}
    raise ValueError("unknown record type")


def _atom(literal: dict) -> str:
    return f"state({literal['variable']},{literal['state']})"


def _body(literals: list[dict]) -> str:
    return ", ".join(("not " if item["negated"] else "") + _atom(item) for item in literals)


def compile_record(text: str) -> str:
    ir = parse_record(text)
    if ir["type"] == "rule":
        body = _body(ir["body"])
        suffix = f" :- {body}" if body else ""
        return f"{ir['p']:.3f}::{_atom(ir['head'])}{suffix}."
    if ir["type"] == "ad":
        body = _body(ir["body"])
        clauses = "; ".join(f"{x['p']:.3f}::{_atom(x['literal'])}" for x in ir["outcomes"])
        suffix = f" :- {body}" if body else ""
        return clauses + suffix + "."
    evidence = "\n".join(f"evidence({'not ' if x['negated'] else ''}{_atom(x)},true)." for x in ir["evidence"])
    query = f"query({'not ' if ir['query']['negated'] else ''}{_atom(ir['query'])})."
    return (evidence + "\n" if evidence else "") + query
