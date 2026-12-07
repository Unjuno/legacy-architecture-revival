"""Select balanced queries and emit target sidecars after input-only audit PASS."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from experiments.r101_teacher_pilot.common import (
    DATA_SEEDS, DERIVED_RELATIONS, PROGRAM_SEEDS, canonical_rules, read_jsonl,
    sha256_file, write_jsonl,
)


def closure_with_min_depth(edges, rules):
    depth = {tuple(map(int, edge)): 0 for edge in edges}
    changed = True
    while changed:
        changed = False
        facts = list(depth.items())
        by_source_relation = {}
        for (source, relation, target), d in facts:
            by_source_relation.setdefault((source, relation), []).append((target, d))
        for (left, right), head in rules.items():
            for source, relation, middle in facts:
                if relation != left:
                    continue
                for target, d2 in by_source_relation.get((middle, right), []):
                    candidate = (source, head, target)
                    new_depth = max(depth[(source, relation, middle)], d2) + 1
                    if candidate not in depth or new_depth < depth[candidate]:
                        depth[candidate] = new_depth
                        changed = True
        if max(depth.values(), default=0) > 4:
            raise RuntimeError("closure exceeded the registered maximum rule depth")
    return depth


def label_root(root: Path):
    manifest = json.loads((root / "input_manifest.json").read_text())
    if manifest.get("stage") != "INPUT_ONLY_PRE_LABEL" or manifest.get("labels_generated") is not False:
        raise ValueError("input-only manifest gate is not open")
    reports = []
    for program_entry in manifest["programs"]:
        program_path = root / program_entry["path"]
        program = json.loads(program_path.read_text())
        program_seed = int(program["program_seed"])
        rules = canonical_rules(program)
        program_dir = program_path.parent
        for split in ("fit", "development"):
            entry = next(x for x in manifest["splits"]
                         if int(x["program_seed"]) == program_seed and x["split"] == split)
            candidate_path = root / entry["inputs_path"]
            candidate_rows = list(read_jsonl(candidate_path))
            audit_rows = {row["graph_id"]: row for row in read_jsonl(root / entry["audit_path"])}
            if len(candidate_rows) != 1200:
                raise ValueError(f"expected 1,200 {program_seed}/{split} inputs")
            rng = np.random.Generator(np.random.PCG64(DATA_SEEDS[program_seed][split] + 1_000_000))
            request_rows, target_rows, depth_rows = [], [], []
            selection_report = {"program_seed": program_seed, "split": split,
                                "graph_clusters": 0, "positive_queries": 0, "negative_queries": 0,
                                "by_depth": {str(d): {"positive": 0, "negative": 0} for d in (1, 2, 3, 4)}}
            for graph in candidate_rows:
                audit = audit_rows[graph["graph_id"]]
                min_depth = closure_with_min_depth(graph["edges"], rules)
                query_rows = []
                target_rows_for_graph = []
                depth_rows_for_graph = []
                for depth in (1, 2, 3, 4):
                    head = 3 + depth
                    pairs = [tuple(map(int, pair)) for pair in graph["candidate_pairs"][str(head)]]
                    positives = [pair for pair in pairs if min_depth.get((pair[0], head, pair[1])) == depth]
                    negatives = [pair for pair in pairs if (pair[0], head, pair[1]) not in min_depth]
                    if not positives or not negatives:
                        raise RuntimeError(f"no balanced candidates at depth {depth} for {graph['graph_id']}")
                    pos = positives[int(rng.integers(0, len(positives)))]
                    neg = negatives[int(rng.integers(0, len(negatives)))]
                    for polarity, pair in ((True, pos), (False, neg)):
                        qid = f"{graph['graph_id']}_q{len(query_rows):02d}"
                        query_rows.append({"query_id": qid, "source": pair[0],
                                           "relation": head, "target": pair[1]})
                        target_rows_for_graph.append({"query_id": qid, "answer": polarity})
                        depth_rows_for_graph.append({"query_id": qid,
                                                     "shortest_depth": depth if polarity else None})
                        selection_report["by_depth"][str(depth)]["positive" if polarity else "negative"] += 1
                        selection_report["positive_queries" if polarity else "negative_queries"] += 1
                request_rows.append({"graph_id": graph["graph_id"], "nodes": graph["nodes"],
                                     "edges": graph["edges"], "queries": query_rows})
                target_rows.append({"graph_id": graph["graph_id"], "targets": target_rows_for_graph})
                depth_rows.append({"graph_id": graph["graph_id"], "audit_depths": depth_rows_for_graph})
                selection_report["graph_clusters"] += 1
            req_path = program_dir / f"{split}_requests.jsonl"
            tgt_path = program_dir / f"{split}_targets.jsonl"
            depth_path = program_dir / f"{split}_proof_depth_audit.jsonl"
            sel_path = program_dir / f"{split}_selection_report.json"
            write_jsonl(req_path, request_rows)
            write_jsonl(tgt_path, target_rows)
            write_jsonl(depth_path, depth_rows)
            sel_path.write_text(json.dumps(selection_report, indent=2, sort_keys=True) + "\n")
            reports.append({"program_seed": program_seed, "split": split,
                            "requests_path": str(req_path.relative_to(root)),
                            "requests_sha256": sha256_file(req_path),
                            "targets_path": str(tgt_path.relative_to(root)),
                            "targets_sha256": sha256_file(tgt_path),
                            "proof_depth_audit_path": str(depth_path.relative_to(root)),
                            "proof_depth_audit_sha256": sha256_file(depth_path),
                            "selection_report_path": str(sel_path.relative_to(root)),
                            "selection_report_sha256": sha256_file(sel_path)})
    output = {"study_id": manifest["study_id"], "stage": "LABELED_AFTER_INPUT_AUDIT",
              "code_freeze_sha256": manifest["code_freeze_sha256"],
              "input_manifest_sha256": sha256_file(root / "input_manifest.json"),
              "labeling_source": "label_inputs.py", "splits": reports}
    path = root / "label_manifest.json"
    path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": output["stage"], "files": len(reports),
                      "manifest_sha256": sha256_file(path)}, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data_root")
    parser.add_argument("--prelabel-audit", required=True)
    args = parser.parse_args()
    report = json.loads(Path(args.prelabel_audit).read_text())
    root = Path(args.data_root)
    if report.get("status") != "PASS" or report.get("errors"):
        raise RuntimeError("independent input audit must PASS before labeling")
    manifest = json.loads((root / "input_manifest.json").read_text())
    if report.get("input_manifest_sha256") != sha256_file(root / "input_manifest.json"):
        raise RuntimeError("pre-label audit is not bound to this input manifest")
    if report.get("code_freeze_sha256") != manifest.get("code_freeze_sha256"):
        raise RuntimeError("pre-label audit is not bound to this code freeze")
    label_root(root)


if __name__ == "__main__":
    main()
