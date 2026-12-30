#!/usr/bin/env python3
"""Independently compile generated typed records and replay every R82 route."""
from __future__ import annotations
import argparse, hashlib, json, math, re, sys, time
from collections import Counter, defaultdict
from pathlib import Path
from problog import get_evaluatable
from problog.program import PrologString

def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text().splitlines() if line]

def strict_compile(text: str, kind: str, schema: dict) -> str:
    if not isinstance(text, str) or "\n" in text or "\r" in text or "{" in text or "}" in text:
        raise ValueError("record must be one-line and brace-free")
    fields = text.split("; ")
    if not fields or fields[0] != f"type:{kind}":
        raise ValueError("record kind mismatch")
    def pairs(value: str, *, child: str | None = None) -> list[list[str]]:
        if value == "none": return []
        out, seen = [], set()
        order = {name: i for i, name in enumerate(schema)}
        for item in value.split(","):
            if item.count("=") != 1: raise ValueError("pair must be alias=value")
            alias, state = item.split("=", 1)
            if alias not in schema or alias == child or alias in seen or state not in ("true", "false"):
                raise ValueError("invalid or duplicate alias/value")
            seen.add(alias); out.append([alias, state])
        if [order[x[0]] for x in out] != sorted(order[x[0]] for x in out):
            raise ValueError("pairs out of canonical order")
        return out
    if kind == "cpt" and len(fields) == 4:
        if not fields[1].startswith("child:") or not fields[2].startswith("parents:") or not fields[3].startswith("p:true="):
            raise ValueError("CPT field order mismatch")
        child = fields[1][6:]
        if child not in schema: raise ValueError("unknown child")
        parent_rows = pairs(fields[2][8:], child=child)
        p_text = fields[3][7:]
        if not re.fullmatch(r"(?:0\.[0-9]{2}|1\.00)", p_text):
            raise ValueError("noncanonical probability")
        p = float(p_text)
        body = [schema[a][v] for a, v in parent_rows]
        return f"{p:.2f}::{schema[child]['true']}; {1-p:.2f}::{schema[child]['false']}" + (" :- " + ", ".join(body) if body else "") + "."
    if kind == "qe" and len(fields) == 3:
        if not fields[1].startswith("evidence:") or not fields[2].startswith("query:"):
            raise ValueError("QE field order mismatch")
        evidence = pairs(fields[1][9:])
        query = pairs(fields[2][6:])
        if len(query) != 1 or query[0][0] in {p[0] for p in evidence}:
            raise ValueError("QE requires one query disjoint from evidence")
        clauses = [f"evidence({schema[a][v]}, true)." for a, v in evidence]
        clauses.append(f"query({schema[query[0][0]][query[0][1]]}).")
        return "\n".join(clauses)
    raise ValueError("field count mismatch or unknown record type")

def solve(program: str) -> tuple[str, float | None, str | None, float]:
    start = time.perf_counter()
    try:
        values = get_evaluatable().create_from(PrologString(program)).evaluate()
        elapsed = time.perf_counter() - start
        if len(values) != 1: return "query_count_error", None, None, elapsed
        result = float(next(iter(values.values())))
        if not math.isfinite(result) or not 0 <= result <= 1: return "invalid_probability", None, None, elapsed
        return "numeric", result, None, elapsed
    except Exception as exc:
        return "solver_error:" + type(exc).__name__, None, str(exc)[:300], time.perf_counter()-start

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--run-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    data = read_jsonl(args.data_dir / "development.jsonl")
    oracle = read_jsonl(args.data_dir / "development_oracle.jsonl")
    data_manifest = json.loads((args.data_dir / "data_manifest.json").read_text())
    audit_path = args.data_dir / "data_audit.json"
    if not audit_path.is_file(): raise SystemExit("INDEPENDENT_DATA_AUDIT_REQUIRED")
    audit = json.loads(audit_path.read_text())
    if (audit.get("status") != "DATA_AND_ORACLE_AUDIT_PASS"
            or audit.get("data_manifest_sha256") != sha((args.data_dir / "data_manifest.json").read_bytes())):
        raise SystemExit("INDEPENDENT_DATA_AUDIT_FAILED_OR_MISMATCHED")
    manifest = json.loads((args.run_dir / "run_manifest.json").read_text())
    if manifest.get("data_manifest_sha256") != sha((args.data_dir / "data_manifest.json").read_bytes()):
        raise SystemExit("DATA_MANIFEST_HASH_MISMATCH")
    if manifest.get("registered_commit") != data_manifest.get("registered_commit"):
        raise SystemExit("REGISTERED_COMMIT_MISMATCH")
    if manifest.get("development_sha256") != data_manifest["files"]["development.jsonl"]["sha256"]:
        raise SystemExit("DEVELOPMENT_INPUT_HASH_MISMATCH")
    if sha((args.data_dir / "development.jsonl").read_bytes()) != manifest.get("development_sha256"):
        raise SystemExit("DEVELOPMENT_FILE_HASH_MISMATCH")
    pred_path = args.run_dir / "predictions.jsonl"
    if manifest.get("status") != "GENERATION_COMPLETE" or sha(pred_path.read_bytes()) != manifest.get("predictions_sha256"):
        raise SystemExit("INCOMPLETE_OR_HASH_MISMATCH_RUN")
    pred = read_jsonl(pred_path)
    if len(pred) != len(data): raise SystemExit("PREDICTION_ROW_COUNT_MISMATCH")
    if [(r["network_id"], r["kind"], r["record_index"]) for r in pred] != [
            (r["network_id"], r["kind"], r["record_index"]) for r in data]:
        raise SystemExit("NETWORK_ORDER_MISMATCH")
    method, seed = manifest["method"], manifest["seed"]
    groups: dict[str, dict] = defaultdict(lambda: {"cpts": [], "qes": []})
    exact = Counter(); token_s = generation_s = compile_s = 0.0
    for gold, row in zip(data, pred):
        if row["method"] != method or row["seed"] != seed or row["kind"] != gold["kind"]:
            raise SystemExit("PREDICTION_IDENTITY_MISMATCH")
        if (row["input"] != gold["input"] or row["record_index"] != gold["record_index"]
                or row["network_schema"] != gold["network_schema"]):
            raise SystemExit("PREDICTION_SOURCE_MISMATCH")
        token_s += row["tokenization_seconds"]; generation_s += row["generation_seconds"]
        target_key = "target_A" if method == "A_direct" else "target_B"
        exact[gold["kind"] + "_exact"] += row["predicted_target"] == gold[target_key]
        compile_start = time.perf_counter()
        if method == "B_typed_ir":
            try:
                compiled = strict_compile(row["predicted_target"], gold["kind"], gold["network_schema"])
                if row.get("predicted_program") != compiled: raise ValueError("runner/compiler replay mismatch")
                status, error = "compiled", None
            except Exception as exc:
                compiled, status, error = None, type(exc).__name__, str(exc)[:300]
        else:
            compiled, status, error = row["predicted_target"], "raw_source", None
            if row.get("predicted_program") != compiled:
                raise SystemExit("DIRECT_SOURCE_ROUTE_MISMATCH")
        compile_elapsed = time.perf_counter() - compile_start
        compile_s += compile_elapsed
        item = {"record_index": gold["record_index"], "kind": gold["kind"],
                "program": compiled, "compile_status": status, "compile_error": error,
                "alias_stratum": gold.get("alias_stratum", "not_applicable"),
                "template_stratum": gold.get("template_stratum", "not_applicable"),
                "compile_seconds": compile_elapsed}
        groups[gold["network_id"]]["cpts" if gold["kind"] == "cpt" else "qes"].append(item)

    per_query = []
    data_qes = [r for r in data if r["kind"] == "qe"]
    if len(data_qes) != len(oracle):
        raise SystemExit("ORACLE_ROW_COUNT_MISMATCH")
    for gold, expected in zip(data_qes, oracle):
        if (gold["network_id"], gold["record_index"]) != (expected["network_id"], expected["record_index"]):
            raise SystemExit("ORACLE_ROW_ID_MISMATCH")
        if abs(float(gold["answer"]) - float(expected["answer"])) > 1e-12:
            raise SystemExit("ORACLE_TARGET_MISMATCH")
        network = groups[gold["network_id"]]
        cpts = sorted(network["cpts"], key=lambda x: x["record_index"])
        qes = {x["record_index"]: x for x in network["qes"]}
        qe = qes[gold["record_index"]]
        programs = [x["program"] for x in cpts]
        assembly_start = time.perf_counter()
        if any(p is None for p in programs) or qe["program"] is None:
            program = None
            assembly_s = time.perf_counter() - assembly_start
            status, answer, error, solver_s = "record_compile_error", None, "one or more predicted targets did not compile", 0.0
        else:
            program = "\n".join(programs + [qe["program"]]) + "\n"
            assembly_s = time.perf_counter() - assembly_start
            status, answer, error, solver_s = solve(program)
        expected_answer = float(expected["answer"])
        correct = status == "numeric" and abs(float(answer) - expected_answer) <= 1e-4
        per_query.append({"network_id": gold["network_id"], "record_index": gold["record_index"],
                          "seed": seed, "method": method, "status": status,
                          "prediction": answer, "gold": expected_answer, "correct": correct,
                          "alias_stratum": gold["alias_stratum"], "template_stratum": gold["template_stratum"],
                          "assembly_seconds": assembly_s, "solver_seconds": solver_s, "error": error})

    oracle_results = []
    for item in oracle:
        status, answer, error, _ = solve(item["program"])
        oracle_results.append({"network_id": item["network_id"], "record_index": item["record_index"],
                               "status": status, "prediction": answer, "gold": item["answer"],
                               "exact": status == "numeric" and abs(answer-float(item["answer"])) <= 1e-12,
                               "error": error})
    n = len(per_query)
    cpt_total = sum(r["kind"] == "cpt" for r in data)
    qe_total = sum(r["kind"] == "qe" for r in data)
    valid = sum(x["status"] == "numeric" for x in per_query)
    correct = sum(x["correct"] for x in per_query)
    by_network = {}
    for network_id in sorted({x["network_id"] for x in per_query}):
        rows = [x for x in per_query if x["network_id"] == network_id]
        by_network[network_id] = {"n": len(rows), "solver_valid": sum(x["status"] == "numeric" for x in rows),
                                  "correct": sum(x["correct"] for x in rows),
                                  "accuracy": sum(x["correct"] for x in rows)/len(rows)}
    status_counts = Counter(x["status"] for x in per_query)
    assembly_s = sum(x["assembly_seconds"] for x in per_query)
    solver_s = sum(x["solver_seconds"] for x in per_query)
    by_cell = {}
    for alias in ("seen_fit", "heldout_development"):
        for template in ("seen_fit", "heldout_development"):
            cell = [x for x in per_query if x["alias_stratum"] == alias and x["template_stratum"] == template]
            by_cell[f"{alias}|{template}"] = {"n": len(cell), "valid": sum(x["status"] == "numeric" for x in cell),
                                                "correct": sum(x["correct"] for x in cell),
                                                "accuracy": sum(x["correct"] for x in cell)/len(cell) if cell else None}
    summary = {
        "study": "R82 tokenizer-compatible typed-record diagnostic", "stage": "DEVELOPMENT_ONLY",
        "method": method, "seed": seed, "status": "INDEPENDENT_ROUTE_REPLAY_COMPLETE",
        "query_total": n, "solver_valid": valid, "solver_validity": valid/n if n else None,
        "numeric_accuracy": correct/n if n else None, "numeric_correct": correct,
        "rmse_valid_only": math.sqrt(sum((x["prediction"]-x["gold"])**2 for x in per_query if x["status"] == "numeric")/valid) if valid else None,
        "cpt_program_exact_count": exact["cpt_exact"], "cpt_program_exact_rate": exact["cpt_exact"]/cpt_total if cpt_total else None,
        "qe_program_exact_count": exact["qe_exact"], "qe_program_exact_rate": exact["qe_exact"]/qe_total if qe_total else None,
        "tokenization_seconds": token_s, "generation_seconds": generation_s,
        "compile_seconds": compile_s, "assembly_seconds": assembly_s, "probabilistic_inference_seconds": solver_s,
        "end_to_end_serving_seconds": token_s + generation_s + compile_s + assembly_s + solver_s,
        "end_to_end_throughput_qps": n/(token_s + generation_s + compile_s + assembly_s + solver_s) if n else None,
        "solver_status_counts": dict(status_counts),
        "by_network": by_network,
        "by_novelty_cell": by_cell,
        "oracle_exact": all(x["exact"] for x in oracle_results),
        "oracle_numeric": len(oracle_results),
        "prediction_sha256": sha(pred_path.read_bytes()),
        "data_manifest_sha256": sha((args.data_dir / "data_manifest.json").read_bytes()),
        "confirmation_created": False, "confirmation_scored": False,
        "H1_confirmation": "NOT_RUN", "H2": "NOT_TESTED", "H3": "NOT_TESTED",
        "limitations": ["synthetic only", "one route/seed replay", "no efficiency or historical-cause claim"],
    }
    result = {"summary": summary, "per_query": per_query, "oracle": oracle_results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(args.output.suffix + ".tmp")
    tmp.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    tmp.replace(args.output)
    print(json.dumps(summary, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
