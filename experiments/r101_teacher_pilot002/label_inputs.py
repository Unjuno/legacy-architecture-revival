"""Select the frozen 20 balanced query records per audited graph."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from experiments.r101_teacher_pilot002.mechanics import STRATA, closure_depth
from experiments.r101_teacher_pilot002.source_guard import verify_frozen_source


def read_jsonl(path):
    with Path(path).open() as f:
        for line in f:
            if line.strip(): yield json.loads(line)


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def label(root: Path, audit_report: Path):
    verify_frozen_source(root, require_head=True)
    report = json.loads(audit_report.read_text())
    manifest_path = root / "input_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    if report.get("status") != "PASS" or report.get("errors"):
        raise RuntimeError("independent input audit must PASS before labeling")
    if report.get("input_manifest_sha256") != sha256(manifest_path):
        raise RuntimeError("input audit does not bind current manifest")
    if manifest.get("stage") != "INPUT_ONLY_PRE_LABEL" or manifest.get("labels_generated") is not False:
        raise RuntimeError("manifest is not pre-label input-only")
    reports = []
    for prog in manifest["programs"]:
        ppath = root / prog["path"]
        program = json.loads(ppath.read_text())
        rules = {tuple(map(int, r["body"])): int(r["head"]) for r in program["rules"]}
        pseed = int(prog["seed"])
        for split in ("fit", "development"):
            entry = next(x for x in manifest["splits"]
                         if int(x["program_seed"]) == pseed and x["split"] == split)
            rng = np.random.Generator(np.random.PCG64(int(entry["data_seed"]) + 1_000_000))
            requests, targets, audit_rows = [], [], []
            input_rows = list(read_jsonl(root / entry["inputs"]))
            metadata = {x["graph_id"]: x for x in read_jsonl(root / entry["audit"])}
            for graph in input_rows:
                closure = closure_depth(graph["edges"], rules)
                queries, target_rows, depth_rows = [], [], []
                used_negative = {h: set() for h in range(4, 8)}
                for head, depth in STRATA:
                    src, dst = map(int, metadata[graph["graph_id"]]["endpoints"][f"{head}:{depth}"])
                    negative_domain = [(s, t) for s in range(64) for t in range(64)
                                       if s != t and (s, head, t) not in closure
                                       and (s, t) not in used_negative[head]]
                    if not negative_domain:
                        raise RuntimeError(f"task infeasible at {graph['graph_id']} head={head} depth={depth}")
                    neg = negative_domain[int(rng.integers(0, len(negative_domain)))]
                    used_negative[head].add(neg)
                    queries.extend([{"source": src, "relation": head, "target": dst, "positive": True,
                                     "stratum": [head, depth]},
                                    {"source": neg[0], "relation": head, "target": neg[1], "positive": False,
                                     "stratum": [head, depth]}])
                rng.shuffle(queries)
                for qi, q in enumerate(queries):
                    qid = f"q{qi:02d}"
                    target_rows.append({"query_id": qid, "answer": bool(q.pop("positive"))})
                    depth_rows.append({"query_id": qid, "stratum": q.pop("stratum")})
                    queries[qi] = {"query_id": qid, **q}
                requests.append({"graph_id": graph["graph_id"], "nodes": 64,
                                 "edges": graph["edges"], "queries": queries})
                targets.append({"graph_id": graph["graph_id"], "targets": target_rows})
                audit_rows.append({"graph_id": graph["graph_id"], "strata": depth_rows})
            pdir = root / f"program_{pseed}"
            out_paths = {}
            for key, values in (("requests", requests), ("targets", targets), ("query_audit", audit_rows)):
                path = pdir / f"{split}_{key}.jsonl"
                with path.open("x") as f:
                    for row in values: f.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
                out_paths[key] = {"path": str(path.relative_to(root)), "sha256": sha256(path)}
            reports.append({"program_seed": pseed, "split": split, "files": out_paths})
    out = {"study_id": manifest["study_id"], "stage": "LABELED_AFTER_INPUT_AUDIT",
           "input_manifest_sha256": sha256(manifest_path), "input_audit_sha256": sha256(audit_report),
           "splits": reports}
    path = root / "label_manifest.json"
    path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("data_root"); ap.add_argument("--input-audit", required=True)
    args = ap.parse_args(); label(Path(args.data_root), Path(args.input_audit))

if __name__ == "__main__": main()
