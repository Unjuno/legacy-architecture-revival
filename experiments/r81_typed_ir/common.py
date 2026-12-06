"""R81 controlled language, schema and typed-IR compilation primitives."""
from __future__ import annotations
import json, math

ALIAS_BANK = (
    ("copper", "silver", "amber", "indigo", "bronze", "platinum", "crimson", "jade"),
    ("cedar", "maple", "willow", "birch", "aspen", "cypress", "spruce", "linden"),
    ("harbor", "meadow", "summit", "valley", "island", "prairie", "canyon", "delta"),
    ("comet", "meteor", "satellite", "rocket", "probe", "lander", "orbiter", "capsule"),
)

FIT_CPT_TEMPLATES = (
    "The chance that {child} is true when {conditions} is {p}.",
    "Given {conditions}, {child} has probability {p} of being true.",
    "If {conditions}, the probability of true for {child} equals {p}.",
    "For {child}, truth is assigned likelihood {p} under {conditions}.",
    "When {conditions}, the true state of {child} occurs with chance {p}.",
    "The conditional probability for {child}=true, with {conditions}, is {p}.",
    "Assuming {conditions}, P({child} true) is {p}.",
    "With {conditions} observed, {child} is true at probability {p}.",
)
DEV_CPT_TEMPLATES = (
    "Under the condition {conditions}, the probability mass on true for {child} is {p}.",
    "The true outcome for {child} has chance {p} in the case {conditions}.",
)
CONF_CPT_TEMPLATES = (
    "For the assignment {conditions}, the probability that {child} takes true is {p}.",
    "In state {conditions}, {child} has a true-state likelihood of {p}.",
)
FIT_Q_TEMPLATES = (
    "{evidence} What is the probability that {query} is true?",
    "Estimate whether {query} is true, given {evidence}.",
    "Find P({query}=true) under the observations {evidence}.",
    "How likely is a true {query} with {evidence}?",
    "Using {evidence}, calculate the chance that {query} is true.",
    "What chance does {query} have of being true if {evidence}?",
    "Determine the posterior for {query}=true after {evidence}.",
    "Given observations {evidence}, report the likelihood of true {query}.",
)
DEV_Q_TEMPLATES = (
    "After observing {evidence}, return the posterior probability of true {query}.",
    "Under evidence {evidence}, how probable is the true state of {query}?",
)
CONF_Q_TEMPLATES = (
    "Condition on {evidence}; what probability remains for {query} being true?",
    "With observations {evidence}, quantify P({query} true).",
)

def stable_atom(network_id: str, node: int, value: str) -> str:
    return f"{network_id.lower()}_v{node}_{value}"

def make_schema(network_id: str, aliases: list[str]) -> dict:
    return {alias: {"true": stable_atom(network_id, i, "true"), "false": stable_atom(network_id, i, "false")}
            for i, alias in enumerate(aliases)}

def schema_text(schema: dict) -> str:
    pairs = [[alias, atoms["true"], atoms["false"]] for alias, atoms in schema.items()]
    return "NETWORK SCHEMA (name | true atom | false atom): " + json.dumps(pairs, separators=(",", ":"))

def cpt_ir(child: str, parents: list[list[str]], p_true: float) -> dict:
    return {"type": "cpt", "child": child, "parents": parents, "p_true": round(float(p_true), 2)}

def qe_ir(evidence: list[list[str]], query: list[str]) -> dict:
    return {"type": "qe", "evidence": evidence, "query": query}

def validate_probability(p) -> float:
    if isinstance(p, bool) or not isinstance(p, (int, float)) or not math.isfinite(p) or not 0 <= p <= 1:
        raise ValueError("probability must be finite and in [0,1]")
    return float(p)

def compile_cpt_ir(ir: dict, schema: dict) -> str:
    if set(ir) != {"type", "child", "parents", "p_true"} or ir["type"] != "cpt":
        raise ValueError("malformed cpt IR fields")
    child = ir["child"]
    if not isinstance(child, str) or child not in schema or not isinstance(ir["parents"], list):
        raise ValueError("unknown child alias")
    p = validate_probability(ir["p_true"])
    body = []
    seen = set()
    for pair in ir["parents"]:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("parent must be [alias,value]")
        alias, value = pair
        if not isinstance(alias, str) or alias not in schema or alias == child or alias in seen or value not in ("true", "false"):
            raise ValueError("unknown parent alias/value")
        seen.add(alias)
        body.append(schema[alias][value])
    heads = f"{p:.2f}::{schema[child]['true']}; {1-p:.2f}::{schema[child]['false']}"
    return heads + (" :- " + ", ".join(body) if body else "") + "."

def compile_qe_ir(ir: dict, schema: dict) -> str:
    if set(ir) != {"type", "evidence", "query"} or ir["type"] != "qe":
        raise ValueError("malformed qe IR fields")
    if not isinstance(ir["evidence"], list):
        raise ValueError("evidence must be a list")
    clauses = []
    seen = set()
    for pair in ir["evidence"]:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("evidence must be [alias,value]")
        alias, value = pair
        if not isinstance(alias, str) or alias not in schema or alias in seen or value not in ("true", "false"):
            raise ValueError("unknown evidence alias/value")
        seen.add(alias)
        clauses.append(f"evidence({schema[alias][value]}, true).")
    query = ir["query"]
    if (not isinstance(query, list) or len(query) != 2 or not isinstance(query[0], str)
            or query[0] not in schema or query[0] in seen or query[1] not in ("true", "false")):
        raise ValueError("invalid query")
    clauses.append(f"query({schema[query[0]][query[1]]}).")
    return "\n".join(clauses)

def ir_target(ir: dict) -> str:
    return json.dumps(ir, sort_keys=True, separators=(",", ":"))

def direct_target(ir: dict, schema: dict) -> str:
    if ir["type"] == "cpt":
        return compile_cpt_ir(ir, schema)
    return compile_qe_ir(ir, schema)

def cpt_text(child: str, parents: list[list[str]], p: float, template: str) -> str:
    conditions = " and ".join(f"{alias} is {value}" for alias, value in parents) if parents else "no other condition"
    return template.format(child=child, conditions=conditions, p=f"{p:.2f}")

def qe_text(evidence: list[list[str]], query: list[str], template: str) -> str:
    ev = " and ".join(f"{alias} is {value}" for alias, value in evidence) if evidence else "no observations"
    return template.format(evidence=ev, query=query[0])

