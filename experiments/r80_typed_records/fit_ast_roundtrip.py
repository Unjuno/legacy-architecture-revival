#!/usr/bin/env python3
"""Encode existing R80 fit targets as a typed generic AST IR and compile back."""
from __future__ import annotations

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

from problog.program import PrologString

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl"
FIT_GROUPS = {"ALARM", "ASIA", "CHILD", "INSURANCE", "MUNIN"}


def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def to_ir(node) -> dict:
    kind = type(node).__name__
    if kind == "AnnotatedDisjunction":
        return {"t": "ad", "h": [to_ir(x) for x in node.heads],
                "b": to_ir(node.body) if node.body is not None else None}
    if kind == "Clause":
        return {"t": "clause", "h": to_ir(node.head), "b": to_ir(node.body)}
    if kind == "Not":
        return {"t": "not", "x": to_ir(node.args[0])}
    if kind in {"And", "Or"}:
        return {"t": "and" if kind == "And" else "or", "xs": [to_ir(x) for x in node.args]}
    if kind == "Constant":
        return {"t": "constant", "s": str(node)}
    if kind == "Term":
        probability = getattr(node, "probability", None)
        if node.arity == 0 and probability is None:
            return {"t": "symbol", "s": str(node)}
        return {"t": "term", "f": str(node.functor),
                "a": [to_ir(x) for x in node.args],
                "p": None if probability is None else str(probability)}
    raise TypeError(f"unsupported ProbLog AST node: {kind}")


def render(ir: dict) -> str:
    kind = ir["t"]
    if kind in {"symbol", "constant"}:
        return ir["s"]
    if kind == "term":
        atom = ir["f"]
        if ir["a"]:
            atom += "(" + ", ".join(render(x) for x in ir["a"]) + ")"
        return (ir["p"] + "::" if ir["p"] is not None else "") + atom
    if kind == "not":
        child = ir["x"]
        value = render(child)
        if child["t"] in {"and", "or", "clause", "ad"}:
            value = "(" + value + ")"
        return "not " + value
    if kind == "and":
        return ", ".join(render(x) for x in ir["xs"])
    if kind == "or":
        return "; ".join(render(x) for x in ir["xs"])
    if kind == "clause":
        return render(ir["h"]) + " :- " + render(ir["b"])
    if kind == "ad":
        head = "; ".join(render(x) for x in ir["h"])
        return head if ir["b"] is None else head + " :- " + render(ir["b"])
    raise ValueError(f"unknown IR node: {kind}")


def compile_row(source_target: str) -> tuple[list[dict], str]:
    original_ast = list(PrologString(source_target))
    ir = [to_ir(node) for node in original_ast]
    compiled = "\n".join(render(node) + "." for node in ir)
    compiled_ast = list(PrologString(compiled))
    if [to_ir(node) for node in compiled_ast] != ir:
        raise ValueError("IR parse-render-parse mismatch")
    return ir, compiled


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-jsonl", type=Path, default=DEFAULT_INPUT)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    source = args.train_jsonl.resolve(strict=True)
    source_bytes = source.read_bytes()
    rows = [json.loads(line) for line in source_bytes.decode("utf-8").splitlines() if line]
    encoded = []
    for row in rows:
        if row.get("split") != "train" or row.get("group") not in FIT_GROUPS:
            raise ValueError("fit-only split/group assertion failed")
        ir, compiled = compile_row(row["target"])
        encoded.append({"group": row["group"], "subnetwork": row["subnetwork"],
                        "split": row["split"], "kind": row["kind"],
                        "record_index": row["record_index"],
                        "source_target_sha256": sha_bytes(row["target"].encode("utf-8")),
                        "ir": ir, "compiled_target": compiled})
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    encoded_raw = "".join(json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"
                          for x in encoded).encode("utf-8")
    encoded_path = output / "fit_ir.jsonl"
    encoded_path.write_bytes(encoded_raw)
    manifest = {
        "study": "R80 fit-only typed AST IR roundtrip",
        "status": "AST_ROUNDTRIP_PASS_AWAITING_SOLVER_PARITY",
        "stage": "EXISTING_FIT_ONLY",
        "source_path": str(source),
        "source_sha256": sha_bytes(source_bytes),
        "problog_version": version("problog"),
        "rows": len(rows),
        "compiled_rows": len(encoded),
        "fit_groups": sorted(FIT_GROUPS),
        "development_confirmation_test_accessed": False,
        "model_run": False,
        "anomalous_alarm_row_preserved": True,
        "ir_sha256": sha_bytes(encoded_raw),
        "generator_sha256": sha_bytes(Path(__file__).read_bytes()),
        "lossless_claim_scope": "AST structural roundtrip for supported nodes; not a learned semantic parser or tokenizer-ready decoder",
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, sort_keys=True))


if __name__ == "__main__":
    main()
