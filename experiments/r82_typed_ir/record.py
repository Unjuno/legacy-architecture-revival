"""Strict parser/compiler for R82's tokenizer-compatible one-line records."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r81_typed_ir"))
from common import compile_cpt_ir, compile_qe_ir


def _format_pairs(pairs: list[list[str]]) -> str:
    if not pairs:
        return "none"
    return ",".join(f"{alias}={value}" for alias, value in pairs)


def format_ir(ir: dict) -> str:
    """Serialize a validated IR dict into the canonical one-line target."""
    if ir.get("type") == "qe" and set(ir) == {"type", "evidence", "query"}:
        return ("type:qe; evidence:" + _format_pairs(ir["evidence"])
                + "; query:" + "=".join(ir["query"]))
    if ir.get("type") == "cpt" and set(ir) == {"type", "child", "parents", "p_true"}:
        p = float(ir["p_true"])
        if not 0 <= p <= 1:
            raise ValueError("probability must be in [0,1]")
        return (f"type:cpt; child:{ir['child']}; parents:{_format_pairs(ir['parents'])}; "
                f"p:true={p:.2f}")
    raise ValueError("malformed typed IR")


def _field(text: str, name: str) -> str:
    prefix = name + ":"
    if not text.startswith(prefix):
        raise ValueError(f"expected field {name}")
    value = text[len(prefix):]
    if not value:
        raise ValueError(f"empty field {name}")
    return value


def _pairs(text: str, schema: dict, *, child: str | None = None) -> list[list[str]]:
    if text == "none":
        return []
    result = []
    seen = set()
    positions = {alias: i for i, alias in enumerate(schema)}
    for item in text.split(","):
        if item.count("=") != 1:
            raise ValueError("pair must be alias=value")
        alias, value = item.split("=", 1)
        if alias not in schema or alias == child or value not in ("true", "false") or alias in seen:
            raise ValueError("invalid or duplicate alias/value pair")
        seen.add(alias)
        result.append([alias, value])
    if [positions[pair[0]] for pair in result] != sorted(positions[pair[0]] for pair in result):
        raise ValueError("pairs must follow network schema order")
    return result


def parse_record(text: str, expected_kind: str, schema: dict) -> dict:
    """Parse one canonical record and return the validated common.py IR."""
    if (not isinstance(text, str) or "\n" in text or "\r" in text
            or "{" in text or "}" in text):
        raise ValueError("record must be one line and brace-free")
    fields = text.split("; ")
    kind = _field(fields[0], "type")
    if kind != expected_kind:
        raise ValueError("record kind mismatch")
    if kind == "qe":
        if len(fields) != 3:
            raise ValueError("QE record must have exactly three fields")
        evidence = _pairs(_field(fields[1], "evidence"), schema)
        query = _pairs(_field(fields[2], "query"), schema)
        if len(query) != 1 or query[0][0] in {pair[0] for pair in evidence}:
            raise ValueError("QE requires one query disjoint from evidence")
        # The query field uses the same alias=value spelling but has cardinality one.
        return {"type": "qe", "evidence": evidence, "query": query[0]}
    if kind == "cpt":
        if len(fields) != 4:
            raise ValueError("CPT record must have exactly four fields")
        child = _field(fields[1], "child")
        if child not in schema:
            raise ValueError("unknown child alias")
        parents = _pairs(_field(fields[2], "parents"), schema, child=child)
        p_text = _field(fields[3], "p")
        match = re.fullmatch(r"true=(0\.[0-9]{2}|1\.00)", p_text)
        if not match:
            raise ValueError("probability must be canonical true=0.00..1.00")
        return {"type": "cpt", "child": child, "parents": parents,
                "p_true": float(match.group(1))}
    raise ValueError("unknown record type")


def compile_record(text: str, expected_kind: str, schema: dict) -> str:
    ir = parse_record(text, expected_kind, schema)
    return compile_qe_ir(ir, schema) if expected_kind == "qe" else compile_cpt_ir(ir, schema)
