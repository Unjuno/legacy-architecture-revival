#!/usr/bin/env python3
"""Independently compile generated typed IR and replay every R81 route."""
from __future__ import annotations
import argparse, hashlib, json, math, sys, time
from collections import Counter, defaultdict
from pathlib import Path
from problog import get_evaluatable
from problog.program import PrologString

def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text().splitlines() if line]

def strict_compile(ir_text: str, kind: str, schema: dict) -> str:
    ir = json.loads(ir_text)
    if kind == "cpt":
        if not isinstance(ir, dict) or set(ir) != {"type", "child", "parents", "p_true"} or ir["type"] != "cpt":
            raise ValueError("malformed CPT IR")
        child, parents, p = ir["child"], ir["parents"], ir["p_true"]
        if not isinstance(child, str) or child not in schema or not isinstance(parents, list):
            raise ValueError("unknown child or invalid parents")
        if isinstance(p, bool) or not isinstance(p, (int, float)) or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("invalid probability")
        seen, body = set(), []
        for pair in parents:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("invalid parent pair")
            alias, value = pair
            if not isinstance(alias, str) or alias not in schema or alias == child or alias in seen or value not in ("true", "false"):
                raise ValueError("invalid parent alias/value")
            seen.add(alias); body.append(schema[alias][value])
        p = float(p)
        heads = f"{p:.2f}::{schema[child]['true']}; {1-p:.2f}::{schema[child]['false']}"
        return heads + (" :- " + ", ".join(body) if body else "") + "."
    if kind == "qe":
        if not isinstance(ir, dict) or set(ir) != {"type", "evidence", "query"} or ir["type"] != "qe":
            raise ValueError("malformed QE IR")
        evidence, query = ir["evidence"], ir["query"]
        if not isinstance(evidence, list): raise ValueError("invalid evidence list")
        clauses, seen = [], set()
        for pair in evidence:
            if not isinstance(pair, list) or len(pair) != 2: raise ValueError("invalid evidence pair")
            alias, value = pair
            if not isinstance(alias, str) or alias not in schema or alias in seen or value not in ("true", "false"):
                raise ValueError("invalid evidence alias/value")
            seen.add(alias); clauses.append(f"evidence({schema[alias][value]}, true).")
        if (not isinstance(query, list) or len(query) != 2 or not isinstance(query[0], str)
                or query[0] not in schema or query[0] in seen or query[1] not in ("true", "false")):
            raise ValueError("invalid query")
        clauses.append(f"query({schema[query[0]][query[1]]}).")
        return "\n".join(clauses)
    raise ValueError("unknown record kind")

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
    if [r["network_id"] for r in pred] != [r["network_id"] for r in data]:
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
            status, answer, error, solver_s = "ir_compile_error", None, "one or more predicted targets did not compile", 0.0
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
        "study": "R81 controlled typed-IR diagnostic", "stage": "DEVELOPMENT_ONLY",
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
