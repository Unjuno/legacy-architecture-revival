#!/usr/bin/env python3
"""Compare R21d output to the archived R21c workload without changing either."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

STRUCTURAL_FIELDS = (
    "seed", "nodes", "degree", "input_sha256",
    "accepted_M0", "accepted_hash_M0", "descriptor_M0", "descriptor_hash_M0", "M0_stats",
    "accepted_Mpath", "accepted_hash_Mpath", "descriptor_Mpath", "descriptor_hash_Mpath", "Mpath_stats",
    "accepted_Q0", "accepted_hash_Q0", "descriptor_Q0", "descriptor_hash_Q0", "Q0_stats",
)

def read_json(path: Path):
    return json.loads(path.read_text())

def run(old_dir: Path, new_dir: Path, output: Path) -> dict:
    old_inputs = read_json(old_dir / "inputs_manifest.json")
    new_inputs = read_json(new_dir / "inputs_manifest.json")
    old_map = {row["path"]: row for row in old_inputs}
    new_map = {row["path"]: row for row in new_inputs}
    same_paths = old_map.keys() == new_map.keys()
    input_rows = []
    for key in sorted(old_map.keys() | new_map.keys()):
        a, b = old_map.get(key), new_map.get(key)
        same_meta = bool(a and b and {k:v for k,v in a.items() if k != "sha256"} == {k:v for k,v in b.items() if k != "sha256"})
        same_sha = bool(a and b and a["sha256"] == b["sha256"])
        input_rows.append({"path":key,"same_metadata":same_meta,"same_sha256":same_sha})
    old_metrics = {row["path"]: row for row in read_json(old_dir / "metrics.json")}
    new_metrics = {row["path"]: row for row in read_json(new_dir / "metrics.json")}
    metric_rows = []
    for key in sorted(old_metrics.keys() | new_metrics.keys()):
        a, b = old_metrics.get(key), new_metrics.get(key)
        equal = bool(a and b and all(a.get(field) == b.get(field) for field in STRUCTURAL_FIELDS))
        metric_rows.append({"path":key,"structural_fields_equal":equal})
    report = {
        "status": "PASS_EXACT_INPUT_AND_STRUCTURAL_OUTPUT_REPLAY" if same_paths and all(x["same_sha256"] and x["same_metadata"] for x in input_rows) and len(metric_rows)==60 and all(x["structural_fields_equal"] for x in metric_rows) else "FAIL",
        "old_archive":str(old_dir),"new_archive":str(new_dir),
        "input_count_old":len(old_inputs),"input_count_new":len(new_inputs),"same_input_path_set":same_paths,
        "same_input_hash_count":sum(x["same_sha256"] for x in input_rows),"same_input_metadata_count":sum(x["same_metadata"] for x in input_rows),
        "metric_count_old":len(old_metrics),"metric_count_new":len(new_metrics),
        "structural_output_parity_count":sum(x["structural_fields_equal"] for x in metric_rows),
        "structural_fields_compared":list(STRUCTURAL_FIELDS),
        "input_rows":input_rows,"metric_rows":metric_rows,
        "scope":"Exact same-workload reproducibility audit; no independent task sample and no H1/H2/H3 inference.",
    }
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("input_rows","metric_rows")},indent=2))
    return report

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--old",type=Path,required=True)
    parser.add_argument("--new",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    run(args.old,args.new,args.output)
