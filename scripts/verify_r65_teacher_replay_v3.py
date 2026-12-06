#!/usr/bin/env python3
"""Recompute saved R65 teacher logits/outcomes and audit the adequacy scores."""
import argparse
import json
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "experiments/r65_neural_to_rule"))
from model_v3 import QueryMarkedRGCN, collate_queries


def read(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--development", required=True)
    p.add_argument("--teacher-dir", required=True)
    p.add_argument("--archive", required=True)
    p.add_argument("--config", default="experiments/r65_neural_to_rule/configuration_v3.json")
    p.add_argument("--report", required=True)
    a = p.parse_args()
    dev = read(a.development)
    archive = read(Path(a.archive) / "predictions.jsonl")
    training = json.loads((Path(a.teacher_dir) / "teacher_training.json").read_text())
    config = json.loads(Path(a.config).read_text())
    errors = []
    by_key = {(int(x["seed"]), x["cluster_id"]): x for x in archive}
    if len(archive) != len(dev) * len(config["teacher"]["seeds"]):
        errors.append("archive_row_count")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    accuracy, cluster = {}, {}
    for seed in config["teacher"]["seeds"]:
        model = QueryMarkedRGCN(hidden=config["teacher"]["width"])
        state = torch.load(Path(a.teacher_dir) / "models" / f"rgcn_seed{seed}.pt", map_location="cpu", weights_only=True)
        model.load_state_dict(state);model.eval()
        correct,total=0,0;ca=[]
        for row in dev:
            saved=by_key.get((seed,row["cluster_id"]))
            if saved is None:
                errors.append(f"missing_cluster:{seed}:{row['cluster_id']}");continue
            logits=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
            if len(saved["queries"])!=len(row["queries"]):errors.append(f"query_count:{seed}:{row['cluster_id']}")
            row_correct=0
            for q,s,z in zip(row["queries"],saved["queries"],logits):
                gold=q["answer"]=="TRUE";pred=bool(float(z)>=0)
                if s["query_id"]!=q["query_id"] or s["gold"]!=q["answer"]:errors.append(f"identity:{seed}:{q['query_id']}")
                if not np.isclose(float(s["logit"]),float(z),rtol=0,atol=1e-7):errors.append(f"logit:{seed}:{q['query_id']}")
                if s["prediction"]!=("TRUE" if pred else "FALSE"):errors.append(f"prediction:{seed}:{q['query_id']}")
                right=pred==gold;row_correct+=int(right);correct+=int(right);total+=1
            cluster_accuracy=row_correct/len(row["queries"])
            if not np.isclose(float(saved["cluster_accuracy"]),cluster_accuracy,atol=1e-12):errors.append(f"archived_cluster_accuracy:{seed}:{row['cluster_id']}")
            ca.append(cluster_accuracy)
        accuracy[str(seed)]=correct/total
        cluster[str(seed)]=ca
        stored=training["seeds"][str(seed)]["development"]["query_accuracy"]
        if not np.isclose(accuracy[str(seed)],stored,atol=1e-12):errors.append(f"training_metric:{seed}")
        stored_clusters=training["seeds"][str(seed)]["development"]["cluster_accuracy"]
        if not np.allclose(ca,stored_clusters,atol=1e-12):errors.append(f"training_cluster_metrics:{seed}")
    out={"status":"PASS" if not errors else "FAIL","errors":len(errors),"first_errors":errors[:50],"clusters_replayed":len(dev),"accuracy":accuracy,"per_cluster_accuracy_rows":{k:len(v) for k,v in cluster.items()},"adequacy_gate_each_seed_at_least_0_95":all(x>=0.95 for x in accuracy.values()),"H2_status":"NOT_RUN_TEACHER_INADEQUATE" if not all(x>=0.95 for x in accuracy.values()) else "AWAITING_EXTRACTION"}
    path=Path(a.report);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(json.dumps(out,sort_keys=True))
    if errors:raise SystemExit(1)


if __name__=="__main__":main()
