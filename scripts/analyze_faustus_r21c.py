#!/usr/bin/env python3
"""Exploratory post-hoc R21c degree-stratum summaries; no primary decision edits."""
import argparse, json, random, statistics
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_RESULT=ROOT/"results/faustus_r21c_provenance_symmetry_20261207_r1"
parser=argparse.ArgumentParser();parser.add_argument("result_dir",nargs="?",default=str(DEFAULT_RESULT));RESULT=Path(parser.parse_args().result_dir)
rows=json.loads((RESULT/"metrics.json").read_text())

def summarize(rows, num, den, seed):
    clusters=defaultdict(list)
    for row in rows:
        clusters[row["seed"]].append(statistics.median(row[num])/statistics.median(row[den]))
    vals=[statistics.mean(clusters[s]) for s in sorted(clusters)]
    rng=random.Random(seed)
    draws=sorted(statistics.mean(rng.choice(vals) for _ in vals) for _ in range(20000))
    return {"mean_ratio":statistics.mean(vals),"seed_cluster_ci95":[draws[499],draws[19499]],
            "seed_clusters":len(vals),"bootstrap_draws":20000,"bootstrap_seed":seed}

out={"status":"EXPLORATORY_POST_HOC","source":"metrics.json",
     "note":"Degree-stratum summaries were not registered as separate decision criteria; overall R21c decisions remain in summary.json.",
     "by_degree":[]}
for degree in (2,8,32):
    group=[r for r in rows if r["degree"]==degree]
    out["by_degree"].append({"degree":degree,"graphs":len(group),
      "Q0_over_M0":summarize(group,"Q0_reps_ns","M0_reps_ns",20261207+degree),
      "Mpath_over_M0":summarize(group,"Mpath_reps_ns","M0_reps_ns",20261307+degree),
      "Q0_over_Mpath_secondary_post_hoc":summarize(group,"Q0_reps_ns","Mpath_reps_ns",20261407+degree),
      "mean_graph_median_ms":{name:statistics.mean(statistics.median(r[f"{name}_reps_ns"]) for r in group)/1e6 for name in ("M0","Q0","Mpath")}})
(RESULT/"exploratory_degree.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
print(json.dumps(out,indent=2))
