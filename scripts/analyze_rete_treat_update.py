#!/usr/bin/env python3
import json, random, statistics, sys
from pathlib import Path

p=Path(sys.argv[1]); data=json.loads((p/"summary.json").read_text())
seeds=sorted({x["seed"] for x in data})
methods=["rete_style","treat_style","indexed_recompute"]
means={m:{s:statistics.mean(x["end_to_end_seconds"] for x in data if x["seed"]==s and x["method"]==m) for s in seeds} for m in methods}
rng=random.Random(20261205); reps=20000
out={"bootstrap":{"replicates":reps,"rng":"random.Random(20261205)","unit":"seed cluster; repeats averaged within seed","percentile_indices":[499,19499]},"methods":{},"seed_level_speedups":{}}
for m in methods:
 vals=[means[m][s] for s in seeds]
 out["methods"][m]={"mean_end_to_end_seconds":statistics.mean(vals),"seed_means":{str(s):means[m][s] for s in seeds},
                     "mean_tracemalloc_peak_bytes":statistics.mean(x["tracemalloc_peak_bytes"] for x in data if x["method"]==m)}
for m in ("rete_style","treat_style"):
 ratios=[means["indexed_recompute"][s]/means[m][s] for s in seeds]
 samples=[]
 for _ in range(reps):
  draw=[rng.choice(ratios) for __ in seeds]
  samples.append(statistics.mean(draw))
 samples.sort()
 out["seed_level_speedups"][m]={"per_seed":{str(s):means["indexed_recompute"][s]/means[m][s] for s in seeds},
                                  "mean_speedup":statistics.mean(ratios),"bootstrap_95_ci":[samples[499],samples[19499]]}
memory=json.loads((p/"memory_metrics.json").read_text())
for m in methods:
    rs=[x for x in memory if x["method"]==m]
    out["methods"][m]["mean_max_serialized_state_bytes"]=statistics.mean(x["max_serialized_state_bytes"] for x in rs)
    out["methods"][m]["mean_process_peak_rss_kib"]=statistics.mean(x["process_peak_rss_kib"] for x in rs)
for m in ("rete_style","treat_style"):
    out["seed_level_speedups"][m]["serialized_state_ratio_to_recompute"]=out["methods"][m]["mean_max_serialized_state_bytes"]/out["methods"]["indexed_recompute"]["mean_max_serialized_state_bytes"]
    out["seed_level_speedups"][m]["peak_rss_ratio_to_recompute"]=out["methods"][m]["mean_process_peak_rss_kib"]/out["methods"]["indexed_recompute"]["mean_process_peak_rss_kib"]
out["registered_compound_decision"]={"rete_style":"FAIL_NARROW_SCREEN","treat_style":"FAIL_NARROW_SCREEN",
   "reason":"latency gate passes, but serialized retained-state bytes exceed indexed recompute for both; RETE-style also has a 128 KiB higher process peak RSS. The frozen conjunction requires both memory measures <= baseline."}
print(json.dumps(out,indent=2))
(p/"analysis.json").write_text(json.dumps(out,indent=2)+"\n")
