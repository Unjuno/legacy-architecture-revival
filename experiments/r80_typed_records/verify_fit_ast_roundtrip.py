#!/usr/bin/env python3
"""Independent fit-only AST and posterior parity verifier.

This file intentionally does not import fit_ast_roundtrip.py.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from importlib.metadata import version
from pathlib import Path

from problog import get_evaluatable
from problog.errors import InconsistentEvidenceError
from problog.program import PrologString

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl"
FIT_GROUPS = {"ALARM", "ASIA", "CHILD", "INSURANCE", "MUNIN"}


def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def ast_ir(node) -> dict:
    kind = type(node).__name__
    if kind == "AnnotatedDisjunction":
        return {"t": "ad", "h": [ast_ir(x) for x in node.heads],
                "b": ast_ir(node.body) if node.body is not None else None}
    if kind == "Clause":
        return {"t": "clause", "h": ast_ir(node.head), "b": ast_ir(node.body)}
    if kind == "Not":
        return {"t": "not", "x": ast_ir(node.args[0])}
    if kind in {"And", "Or"}:
        return {"t": "and" if kind == "And" else "or", "xs": [ast_ir(x) for x in node.args]}
    if kind == "Constant":
        return {"t": "constant", "s": str(node)}
    if kind == "Term":
        probability = getattr(node, "probability", None)
        if node.arity == 0 and probability is None:
            return {"t": "symbol", "s": str(node)}
        return {"t": "term", "f": str(node.functor), "a": [ast_ir(x) for x in node.args],
                "p": None if probability is None else str(probability)}
    raise TypeError(f"unsupported AST node: {kind}")


def render_ir(ir: dict) -> str:
    kind = ir["t"]
    if kind in {"symbol", "constant"}:
        return ir["s"]
    if kind == "term":
        atom = ir["f"]
        if ir["a"]:
            atom += "(" + ", ".join(render_ir(x) for x in ir["a"]) + ")"
        return (ir["p"] + "::" if ir["p"] is not None else "") + atom
    if kind == "not":
        child = ir["x"]
        text = render_ir(child)
        if child["t"] in {"and", "or", "clause", "ad"}:
            text = "(" + text + ")"
        return "not " + text
    if kind == "and":
        return ", ".join(render_ir(x) for x in ir["xs"])
    if kind == "or":
        return "; ".join(render_ir(x) for x in ir["xs"])
    if kind == "clause":
        return render_ir(ir["h"]) + " :- " + render_ir(ir["b"])
    if kind == "ad":
        heads = "; ".join(render_ir(x) for x in ir["h"])
        return heads if ir["b"] is None else heads + " :- " + render_ir(ir["b"])
    raise ValueError(f"unknown IR type: {kind}")


def solve(program: str) -> dict:
    try:
        values = get_evaluatable().create_from(PrologString(program)).evaluate()
    except InconsistentEvidenceError:
        return {"status": "inconsistent_evidence", "probability": None}
    except Exception as exc:
        return {"status": "solver_error:" + type(exc).__name__, "probability": None}
    if len(values) != 1:
        return {"status": "query_count_error", "probability": None}
    try:
        value = float(next(iter(values.values())))
    except Exception:
        return {"status": "non_numeric_result", "probability": None}
    if not math.isfinite(value):
        return {"status": "non_finite_result", "probability": None}
    return {"status": "numeric", "probability": value}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-jsonl", type=Path, default=DEFAULT_INPUT)
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    source = args.train_jsonl.resolve(strict=True)
    source_bytes = source.read_bytes()
    source_rows = [json.loads(line) for line in source_bytes.decode("utf-8").splitlines() if line]
    run_dir = args.run_dir.resolve(strict=True)
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest["source_sha256"] != sha_bytes(source_bytes) or manifest["rows"] != len(source_rows):
        raise ValueError("run/source binding mismatch")
    encoded_rows = [json.loads(line) for line in (run_dir / "fit_ir.jsonl").read_text(encoding="utf-8").splitlines() if line]
    if len(encoded_rows) != len(source_rows) or manifest["ir_sha256"] != sha_bytes((run_dir / "fit_ir.jsonl").read_bytes()):
        raise ValueError("IR file hash/row count mismatch")
    orig_premises = defaultdict(list)
    comp_premises = defaultdict(list)
    qes = []
    ast_rows_checked = 0
    for source_row, encoded in zip(source_rows, encoded_rows):
        if source_row.get("split") != "train" or source_row.get("group") not in FIT_GROUPS:
            raise ValueError("non-fit source row in input")
        identity = ("group", "subnetwork", "split", "kind", "record_index")
        if any(source_row.get(k) != encoded.get(k) for k in identity):
            raise ValueError("IR row identity mismatch")
        target = source_row["target"]
        if encoded["source_target_sha256"] != sha_bytes(target.encode("utf-8")):
            raise ValueError("source target hash mismatch")
        parsed_original = [ast_ir(node) for node in PrologString(target)]
        if parsed_original != encoded["ir"]:
            raise ValueError("original AST differs from encoded IR")
        expected_compiled = "\n".join(render_ir(node) + "." for node in encoded["ir"])
        if expected_compiled != encoded["compiled_target"]:
            raise ValueError("independent IR emitter differs from saved compiled target")
        parsed_compiled = [ast_ir(node) for node in PrologString(encoded["compiled_target"])]
        if parsed_compiled != encoded["ir"]:
            raise ValueError("compiled AST differs from encoded IR")
        ast_rows_checked += 1
        net = (source_row["group"], source_row["subnetwork"])
        if source_row["kind"] == "premise":
            orig_premises[net].append(target)
            comp_premises[net].append(encoded["compiled_target"])
        elif source_row["kind"] == "qe":
            qes.append((source_row, encoded, net))
        else:
            raise ValueError("unknown fit row kind")

    results = []
    mismatches = []
    max_abs = 0.0
    for source_row, encoded, net in qes:
        original_program = "\n".join(orig_premises[net]) + "\n" + source_row["target"]
        compiled_program = "\n".join(comp_premises[net]) + "\n" + encoded["compiled_target"]
        original_result = solve(original_program)
        compiled_result = solve(compiled_program)
        equal = original_result["status"] == compiled_result["status"]
        diff = None
        if equal and original_result["status"] == "numeric":
            diff = abs(original_result["probability"] - compiled_result["probability"])
            max_abs = max(max_abs, diff)
            equal = diff <= 1e-12
        row = {"group": source_row["group"], "subnetwork": source_row["subnetwork"],
               "record_index": source_row["record_index"], "original": original_result,
               "compiled": compiled_result, "absolute_difference": diff,
               "status": "PASS" if equal else "MISMATCH"}
        results.append(row)
        if not equal:
            mismatches.append(row)
    numeric = sum(row["original"]["status"] == "numeric" for row in results)
    inconsistent = sum(row["original"]["status"] == "inconsistent_evidence" for row in results)
    status = "PASS_FIT_AST_AND_POSTERIOR_PARITY" if not mismatches and numeric + inconsistent == len(qes) else "FAIL_PARITY"
    report = {
        "study": "R80 fit-only typed AST IR roundtrip independent verification",
        "status": status,
        "stage": "EXISTING_FIT_ONLY",
        "problog_version": version("problog"),
        "source_sha256": sha_bytes(source_bytes),
        "ir_sha256": manifest["ir_sha256"],
        "ast_rows_checked": ast_rows_checked,
        "query_rows_checked": len(results),
        "numeric_queries": numeric,
        "inconsistent_evidence_queries": inconsistent,
        "mismatches": len(mismatches),
        "max_absolute_probability_difference": max_abs,
        "query_results": results,
        "development_confirmation_test_accessed": False,
        "model_run": False,
        "efficiency_claim": False,
        "limits": ["Existing-fit conformance only; not independent semantic annotation.",
                   "The original official target may itself disagree with its natural-language input.",
                   "No learned language-to-symbol mapping, tokenizer/model path, H1/H2/H3, or efficiency was tested."]}
    out = args.output.resolve()
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "ast_rows_checked", "query_rows_checked",
                                            "numeric_queries", "inconsistent_evidence_queries",
                                            "mismatches", "max_absolute_probability_difference")}, sort_keys=True))
    if status != "PASS_FIT_AST_AND_POSTERIOR_PARITY":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
