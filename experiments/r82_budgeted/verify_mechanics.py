#!/usr/bin/env python3
"""Finite, independent audit of R82 order-invariant record canonicalization."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from record_order_invariant import compile_record, parse_record
import importlib.util

def load_local(name):
    path = Path(__file__).with_name(name + ".py")
    spec = importlib.util.spec_from_file_location("r82_budgeted_" + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

independent_record_compile = load_local("audit_data").independent_record_compile
strict_compile = load_local("verify_route").strict_compile


def reference_pairs(text: str, schema: dict, child: str | None = None) -> list[list[str]]:
    if text == "none":
        return []
    parsed = []
    names = set()
    for token in text.split(","):
        if token.count("=") != 1:
            raise ValueError("bad pair")
        name, value = token.split("=", 1)
        if name not in schema or name == child or name in names or value not in ("true", "false"):
            raise ValueError("bad pair")
        names.add(name)
        parsed.append((list(schema).index(name), [name, value]))
    return [pair for _, pair in sorted(parsed)]


def reference_compile(text: str, kind: str, schema: dict) -> tuple[dict, str]:
    fields = text.split("; ")
    keyvals = [field.split(":", 1) for field in fields]
    if any(len(item) != 2 for item in keyvals):
        raise ValueError("bad fields")
    values = dict(keyvals)
    if kind == "cpt":
        if len(fields) != 4 or values.get("type") != "cpt":
            raise ValueError("bad cpt")
        child = values.get("child")
        if child not in schema:
            raise ValueError("bad child")
        parents = reference_pairs(values.get("parents", ""), schema, child)
        ptext = values.get("p", "")
        if not (len(ptext) == 9 and ptext.startswith("true=") and ptext[-2:].isdigit()):
            raise ValueError("bad probability")
        probability = float(ptext[5:])
        if not 0 <= probability <= 1:
            raise ValueError("probability range")
        body = [schema[name][value] for name, value in parents]
        heads = f"{probability:.2f}::{schema[child]['true']}; {1-probability:.2f}::{schema[child]['false']}"
        source = heads + (" :- " + ", ".join(body) if body else "") + "."
        return {"type": "cpt", "child": child, "parents": parents, "p_true": probability}, source
    if kind == "qe":
        if len(fields) != 3 or values.get("type") != "qe":
            raise ValueError("bad qe")
        evidence = reference_pairs(values.get("evidence", ""), schema)
        query = reference_pairs(values.get("query", ""), schema)
        if len(query) != 1 or query[0][0] in {pair[0] for pair in evidence}:
            raise ValueError("bad query")
        source = "\n".join([*(f"evidence({schema[name][value]}, true)." for name, value in evidence),
                             f"query({schema[query[0][0]][query[0][1]]})."])
        return {"type": "qe", "evidence": evidence, "query": query[0]}, source
    raise ValueError("bad kind")


def permutations(items: tuple[str, ...]):
    yield ()
    for size in range(1, len(items) + 1):
        yield from itertools.permutations(items, size)


def check_reject(text: str, kind: str, schema: dict) -> None:
    try:
        parse_record(text, kind, schema)
    except ValueError:
        return
    raise AssertionError(f"malformed input accepted: {text}")


def main() -> None:
    schema = {
        "oak": {"true": "n0_true", "false": "n0_false"},
        "elm": {"true": "n1_true", "false": "n1_false"},
        "fir": {"true": "n2_true", "false": "n2_false"},
        "ash": {"true": "n3_true", "false": "n3_false"},
    }
    aliases = ("elm", "fir", "ash")
    valid = 0
    for order in permutations(aliases):
        assignments = tuple((name, "true" if i % 2 == 0 else "false") for i, name in enumerate(order))
        pair_text = ",".join(f"{name}={value}" for name, value in assignments) if assignments else "none"
        cpt = f"type:cpt; child:oak; parents:{pair_text}; p:true=0.70"
        qe = f"type:qe; evidence:{pair_text}; query:oak=true"
        for kind, record in (("cpt", cpt), ("qe", qe)):
            ref_ir, ref_source = reference_compile(record, kind, schema)
            observed_ir = parse_record(record, kind, schema)
            observed_source = compile_record(record, kind, schema)
            assert observed_ir == ref_ir, (kind, order, observed_ir, ref_ir)
            assert observed_source == ref_source, (kind, order, observed_source, ref_source)
            assert independent_record_compile(record, kind, schema) == ref_source
            assert strict_compile(record, kind, schema) == ref_source
            valid += 1

    malformed = [
        ("type:cpt; child:oak; parents:elm=true,elm=false; p:true=0.70", "cpt"),
        ("type:cpt; child:oak; parents:unknown=true; p:true=0.70", "cpt"),
        ("type:cpt; child:oak; parents:elm=maybe; p:true=0.70", "cpt"),
        ("type:cpt; child:oak; parents:oak=true; p:true=0.70", "cpt"),
        ("type:qe; evidence:elm=true; query:elm=true", "qe"),
        ("type:qe; evidence:elm=true,elm=false; query:oak=true", "qe"),
        ("type:qe; evidence:elm=maybe; query:oak=true", "qe"),
        ("type:qe; evidence:none; query:oak=true; extra:x", "qe"),
    ]
    for record, kind in malformed:
        check_reject(record, kind, schema)
        for compiler in (independent_record_compile, strict_compile):
            try:
                compiler(record, kind, schema)
            except ValueError:
                continue
            raise AssertionError(f"malformed record accepted by independent compiler: {record}")
    print(json.dumps({"status": "PASS_BOUNDED_CANONICALIZATION_MECHANICS",
                      "valid_permutation_cases": valid, "malformed_rejections": len(malformed),
                      "independent_auditor_and_verifier_compilers": "MATCHED_REFERENCE",
                      "confirmation_or_task_data": "NOT_CREATED_OR_ACCESSED"}, indent=2))


if __name__ == "__main__":
    main()
