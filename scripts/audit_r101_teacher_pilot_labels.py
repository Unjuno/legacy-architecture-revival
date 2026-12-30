#!/usr/bin/env python3
"""Independent relational-join audit of R101 pilot labels and proof depths."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def read_jsonl(path):
    with Path(path).open() as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def join_closure_with_depth(extensional, rule_rows):
    """Independent level-synchronous join; the first discoverable depth wins."""
    proof = {tuple(map(int, fact)): 0 for fact in extensional}
    for current_depth in range(1, 5):
        snapshot = list(proof.items())
        right_index = {}
        for (source, relation, target), depth in snapshot:
            right_index.setdefault((source, relation), []).append((target, depth))
        additions = {}
        for rule in rule_rows:
            first_relation, second_relation = map(int, rule["body"])
            head_relation = int(rule["head"])
            for (source, relation, middle), left_depth in snapshot:
                if relation != first_relation:
                    continue
                for target, right_depth in right_index.get((middle, second_relation), []):
                    derived_depth = max(left_depth, right_depth) + 1
                    if derived_depth != current_depth:
                        continue
                    fact = (source, head_relation, target)
                    if fact not in proof:
                        additions[fact] = current_depth
        if additions:
            proof.update(additions)
    return proof


def audit(root: Path, prelabel_report_path: Path):
    pre = json.loads(prelabel_report_path.read_text())
    input_manifest_path = root / "input_manifest.json"
    if pre.get("status") != "PASS" or pre.get("errors"):
        raise ValueError("pre-label input audit did not PASS")
    if pre.get("input_manifest_sha256") != sha(input_manifest_path):
        raise ValueError("pre-label audit does not bind current input manifest")
    input_manifest = json.loads(input_manifest_path.read_text())
    label_manifest_path = root / "label_manifest.json"
    label_manifest = json.loads(label_manifest_path.read_text())
    if label_manifest.get("input_manifest_sha256") != sha(input_manifest_path):
        raise ValueError("label manifest is not bound to input manifest")
    if label_manifest.get("code_freeze_sha256") != input_manifest.get("code_freeze_sha256"):
        raise ValueError("label manifest is not bound to code freeze")
    if pre.get("code_freeze_sha256") != input_manifest.get("code_freeze_sha256"):
        raise ValueError("pre-label audit is not bound to code freeze")
    if label_manifest.get("stage") != "LABELED_AFTER_INPUT_AUDIT":
        raise ValueError("wrong label stage")
    if len(label_manifest.get("splits", [])) != 6:
        raise ValueError("missing program/split files")
    errors = []
    summary = []
    seen = {"fit": set(), "development": set()}
    for program_entry in input_manifest["programs"]:
        program_path = root / program_entry["path"]
        if sha(program_path) != program_entry["sha256"]:
            raise ValueError("program table hash mismatch")
        program = json.loads(program_path.read_text())
        rules = program["rules"]
        pseed = int(program["program_seed"])
        for split in ("fit", "development"):
            candidate_entry = next(x for x in input_manifest["splits"]
                                   if int(x["program_seed"]) == pseed and x["split"] == split)
            label_entry = next(x for x in label_manifest["splits"]
                               if int(x["program_seed"]) == pseed and x["split"] == split)
            for relkey, hashkey in (("inputs_path", "inputs_sha256"), ("audit_path", "audit_sha256")):
                path = root / candidate_entry[relkey]
                if sha(path) != candidate_entry[hashkey]:
                    raise ValueError(f"input/audit hash mismatch: {path}")
            for path_key, hash_key in (("requests_path", "requests_sha256"),
                                       ("targets_path", "targets_sha256"),
                                       ("proof_depth_audit_path", "proof_depth_audit_sha256"),
                                       ("selection_report_path", "selection_report_sha256")):
                path = root / label_entry[path_key]
                if sha(path) != label_entry[hash_key]:
                    raise ValueError(f"label output hash mismatch: {path}")
            candidate_rows = {x["graph_id"]: x for x in read_jsonl(root / candidate_entry["inputs_path"])}
            request_rows = {x["graph_id"]: x for x in read_jsonl(root / label_entry["requests_path"])}
            target_rows = {x["graph_id"]: x for x in read_jsonl(root / label_entry["targets_path"])}
            depth_rows = {x["graph_id"]: x for x in read_jsonl(root / label_entry["proof_depth_audit_path"])}
            audit_rows = {x["graph_id"]: x for x in read_jsonl(root / candidate_entry["audit_path"])}
            if not (len(candidate_rows) == len(request_rows) == len(target_rows) == len(depth_rows) == 1200):
                raise ValueError(f"program {pseed}/{split}: expected 1,200 aligned rows")
            if (set(candidate_rows) != set(request_rows) or set(candidate_rows) != set(target_rows)
                    or set(candidate_rows) != set(depth_rows)):
                raise ValueError(f"program {pseed}/{split}: graph IDs differ across artifacts")
            counts = {str(d): {"correct": 0, "total": 0, "positive": 0, "negative": 0}
                      for d in (1, 2, 3, 4)}
            for graph_id, candidate in candidate_rows.items():
                if graph_id in seen[split]:
                    raise ValueError(f"graph ID reused across program blocks: {graph_id}")
                seen[split].add(graph_id)
                request = request_rows[graph_id]
                targets = target_rows[graph_id]["targets"]
                depth_audit = depth_rows[graph_id]["audit_depths"]
                if set(request) != {"graph_id", "nodes", "edges", "queries"}:
                    raise ValueError(f"{graph_id}: request has extra/missing keys")
                if request["nodes"] != candidate["nodes"] or request["edges"] != candidate["edges"]:
                    raise ValueError(f"{graph_id}: serving input graph differs from candidate input")
                candidate_pool = candidate["candidate_pairs"]
                qids = [q["query_id"] for q in request["queries"]]
                tqids = [t["query_id"] for t in targets]
                if (len(request["queries"]) != 8 or len(targets) != 8 or len(depth_audit) != 8
                        or len(set(qids)) != 8 or set(qids) != set(tqids)
                        or set(qids) != {x["query_id"] for x in depth_audit}):
                    raise ValueError(f"{graph_id}: query/target count or IDs invalid")
                proof = join_closure_with_depth(candidate["edges"], rules)
                tgt = {t["query_id"]: t for t in targets}
                aud = {t["query_id"]: t for t in depth_audit}
                local = {str(d): {"positive": 0, "negative": 0} for d in (1, 2, 3, 4)}
                for query in request["queries"]:
                    head = int(query["relation"])
                    pair = (int(query["source"]), int(query["target"]))
                    if pair not in {tuple(map(int, p)) for p in candidate_pool[str(head)]}:
                        raise ValueError(f"{graph_id}: selected query not in audited candidate pool")
                    label = tgt[query["query_id"]]
                    if set(label) != {"query_id", "answer"}:
                        raise ValueError(f"{graph_id}: target row schema mismatch")
                    depth_label = aud[query["query_id"]]
                    if set(depth_label) != {"query_id", "shortest_depth"}:
                        raise ValueError(f"{graph_id}: proof-depth audit schema mismatch")
                    oracle_depth = proof.get((pair[0], head, pair[1]))
                    oracle_answer = oracle_depth is not None
                    if bool(label["answer"]) != oracle_answer:
                        raise ValueError(f"{graph_id}/{query['query_id']}: answer mismatch")
                    if oracle_answer:
                        if int(depth_label["shortest_depth"]) != oracle_depth:
                            raise ValueError(f"{graph_id}/{query['query_id']}: shortest depth mismatch")
                        depth = int(oracle_depth)
                    else:
                        if depth_label["shortest_depth"] is not None:
                            raise ValueError(f"{graph_id}/{query['query_id']}: negative has depth")
                        depth = int(query["relation"]) - 3
                    if oracle_answer and oracle_depth not in (1, 2, 3, 4):
                        raise ValueError(f"{graph_id}/{query['query_id']}: positive depth outside strata")
                    if query["relation"] != 3 + depth:
                        raise ValueError(f"{graph_id}/{query['query_id']}: query head/depth mismatch")
                    local[str(depth)]["positive" if oracle_answer else "negative"] += 1
                    counts[str(depth)]["total"] += 1
                    counts[str(depth)]["positive" if oracle_answer else "negative"] += 1
                for depth in (1, 2, 3, 4):
                    if local[str(depth)] != {"positive": 1, "negative": 1}:
                        raise ValueError(f"{graph_id}: depth {depth} query balance mismatch: {local[str(depth)]}")
                    counts[str(depth)]["correct"] += 2
            selection_path = root / label_entry["selection_report_path"]
            selection = json.loads(selection_path.read_text())
            if int(selection["graph_clusters"]) != 1200 or selection["by_depth"] != {
                    str(d): {"positive": 1200, "negative": 1200} for d in (1, 2, 3, 4)}:
                raise ValueError(f"program {pseed}/{split}: selection report mismatch")
            summary.append({"program_seed": pseed, "split": split, "graphs": 1200,
                            "queries": 9600, "by_depth": counts})
    if seen["fit"] & seen["development"]:
        raise ValueError("fit/development graph IDs overlap")
    return {"status": "PASS", "errors": [], "summary": summary,
            "input_manifest_sha256": sha(input_manifest_path),
            "label_manifest_sha256": sha(label_manifest_path),
            "code_freeze_sha256": input_manifest["code_freeze_sha256"],
            "fit_graphs": len(seen["fit"]), "development_graphs": len(seen["development"])}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data_root")
    parser.add_argument("--prelabel-audit", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    try:
        result = audit(Path(args.data_root), Path(args.prelabel_audit))
    except Exception as exc:
        result = {"status": "FAIL", "errors": [f"{type(exc).__name__}: {exc}"]}
    Path(args.report).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "errors": result.get("errors", [])}, sort_keys=True))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
