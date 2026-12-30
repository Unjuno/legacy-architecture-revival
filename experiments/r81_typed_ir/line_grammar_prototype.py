"""Proposed data-free line grammar prototype for a future R81 attempt."""
from __future__ import annotations
import itertools
from typing import Any

VALUES = ("true", "false")
PROBS = ("0.10", "0.20", "0.30", "0.40", "0.60", "0.70", "0.80", "0.90")

def encode_ir(ir: dict[str, Any]) -> str:
    if ir.get("type") == "qe" and set(ir) == {"type", "evidence", "query"}:
        fields = ["QE", "EVID"]
        for alias, value in ir["evidence"]:
            fields.extend((alias, value))
        query = ir["query"]
        return " ".join(fields + ["ASK", query[0], query[1], "END"])
    if ir.get("type") == "cpt" and set(ir) == {"type", "child", "parents", "p_true"}:
        p = f"{float(ir['p_true']):.2f}"
        if p not in PROBS:
            raise ValueError("probability outside frozen CPT support")
        fields = ["CPT", "CHILD", ir["child"], "PARENTS"]
        if not ir["parents"]:
            fields.append("NONE")
        else:
            for alias, value in ir["parents"]:
                fields.extend((alias, value))
        return " ".join(fields + ["TRUEPROB", p, "END"])
    raise ValueError("invalid IR type or fields")

def decode_target(target: str, node_aliases: tuple[str, ...] | list[str]) -> dict[str, Any]:
    t = target.split()
    known_aliases = set(node_aliases)
    if not t or t[-1] != "END":
        raise ValueError("missing terminal END")
    if t[0] == "QE":
        if len(t) < 6 or t[1] != "EVID" or "ASK" not in t:
            raise ValueError("malformed QE header")
        ask = t.index("ASK")
        if ask + 4 != len(t):
            raise ValueError("malformed QE query tail")
        ev_tokens = t[2:ask]
        if len(ev_tokens) % 2:
            raise ValueError("malformed QE evidence pairs")
        evidence = [ev_tokens[i:i+2] for i in range(0, len(ev_tokens), 2)]
        query = t[ask+1:ask+3]
        pairs = evidence + [query]
        aliases = [p[0] for p in pairs]
        if any(a not in known_aliases for a in aliases) or len(set(aliases)) != len(aliases):
            raise ValueError("unknown or duplicate alias")
        if [p[0] for p in evidence] != sorted((p[0] for p in evidence), key=node_aliases.index):
            raise ValueError("evidence pairs are not in canonical node order")
        if any(v not in VALUES for _, v in pairs):
            raise ValueError("invalid state value")
        return {"type":"qe", "evidence":evidence, "query":query}
    if t[0] == "CPT":
        if len(t) < 8 or t[1] != "CHILD" or t[3] != "PARENTS" or "TRUEPROB" not in t:
            raise ValueError("malformed CPT header")
        prob_i = t.index("TRUEPROB")
        if prob_i + 3 != len(t):
            raise ValueError("malformed CPT probability tail")
        child = t[2]
        parent_tokens = t[4:prob_i]
        if parent_tokens == ["NONE"]:
            parents = []
        elif parent_tokens and len(parent_tokens) % 2 == 0:
            parents = [parent_tokens[i:i+2] for i in range(0, len(parent_tokens), 2)]
        else:
            raise ValueError("malformed CPT parent pairs")
        pairs = parents
        aliases = [child] + [p[0] for p in pairs]
        if any(a not in known_aliases for a in aliases) or len(set(aliases)) != len(aliases):
            raise ValueError("unknown, child-equal or duplicate alias")
        if len(parents) > 2 or any(v not in VALUES for _, v in pairs):
            raise ValueError("invalid parent count or state value")
        if [p[0] for p in parents] != sorted((p[0] for p in parents), key=node_aliases.index):
            raise ValueError("parent pairs are not in canonical node order")
        p = t[prob_i+1]
        if p not in PROBS:
            raise ValueError("probability outside frozen CPT support")
        return {"type":"cpt", "child":child, "parents":parents, "p_true":float(p)}
    raise ValueError("unknown record type")

def enumerate_ir(aliases: tuple[str, ...]):
    # QEs: every query node/state; each other node absent or assigned either state.
    for qi, query in enumerate(aliases):
        rest = [a for i, a in enumerate(aliases) if i != qi]
        for states in itertools.product((None, *VALUES), repeat=len(rest)):
            ev = [[a, v] for a, v in zip(rest, states) if v is not None]
            for qv in VALUES:
                yield {"type":"qe", "evidence":ev, "query":[query,qv]}
    # CPTs: zero, one or two distinct parents; all assignments and frozen probabilities.
    for ci, child in enumerate(aliases):
        candidates = [a for i,a in enumerate(aliases) if i != ci]
        for nparents in range(3):
            for chosen in itertools.combinations(candidates, nparents):
                for states in itertools.product(VALUES, repeat=nparents):
                    parents = [[a,v] for a,v in zip(chosen,states)]
                    for p in PROBS:
                        yield {"type":"cpt", "child":child, "parents":parents, "p_true":float(p)}
