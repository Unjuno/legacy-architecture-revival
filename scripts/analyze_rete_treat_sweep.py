#!/usr/bin/env python3
import json,random,statistics,sys
from pathlib import Path
p=Path(sys.argv[1]); summary=json.loads((p/"summary.json").read_text()); raw=[json.loads(x) for x in (p/"raw_updates.jsonl").read_text().splitlines()]; memory=json.loads((p/"memory_metrics.json").read_text())
rng=random.Random(20261206); B=20000; methods=("rete_style","treat_style","adaptive_join_recompute")
out={"bootstrap":{"replicates":B,"rng":"random.Random(20261206)","unit":"seed; 3 timed repetitions averaged within seed","percentile_indices":[499,19499]},"cells":{}}
def pct(vals,p):
 vals=sorted(vals); return vals[round((len(vals)-1)*p)]
for scale in ("small","large"):
 for regime in ("irrelevant","isolated_alpha","join_completing","mixed_random"):
  key=f"{scale}/{regime}"; out["cells"][key]={"methods":{}}
  by={m:{s:statistics.mean(x["end_to_end_seconds"] for x in summary if x["scale"]==scale and x["regime"]==regime and x["seed"]==s and x["method"]==m) for s in (11,23,37,41,59)} for m in methods}
  mem={m:{s:next(x for x in memory if x["scale"]==scale and x["regime"]==regime and x["seed"]==s and x["method"]==m) for s in (11,23,37,41,59)} for m in methods}
  for m in methods:
   vals=[by[m][s] for s in (11,23,37,41,59)]
   rr=[x["max_serialized_state_bytes"] for x in mem[m].values()]; rss=[x["process_peak_rss_kib"] for x in mem[m].values()]
   lat=[x["latency_seconds"] for x in raw if x["scale"]==scale and x["regime"]==regime and x["method"]==m]
   out["cells"][key]["methods"][m]={"mean_end_to_end_seconds":statistics.mean(vals),"per_seed_seconds":{str(s):by[m][s] for s in by[m]},"event_latency_median_seconds":statistics.median(lat),"event_latency_p95_seconds":pct(lat,.95),"mean_max_serialized_state_bytes":statistics.mean(rr),"mean_process_peak_rss_kib":statistics.mean(rss)}
  for m in ("rete_style","treat_style"):
   ratios=[by["adaptive_join_recompute"][s]/by[m][s] for s in by[m]]; boots=[]
   for _ in range(B): boots.append(statistics.mean(rng.choice(ratios) for __ in ratios))
   boots.sort(); lo,hi=boots[499],boots[19499]; mean=statistics.mean(ratios)
   state_ratio=out["cells"][key]["methods"][m]["mean_max_serialized_state_bytes"]/out["cells"][key]["methods"]["adaptive_join_recompute"]["mean_max_serialized_state_bytes"]
   rss_ratio=out["cells"][key]["methods"][m]["mean_process_peak_rss_kib"]/out["cells"][key]["methods"]["adaptive_join_recompute"]["mean_process_peak_rss_kib"]
   memory_ok=state_ratio<=1.0 and rss_ratio<=1.0
   if mean>=2 and lo>1 and memory_ok: status="PASS"
   elif hi<2 or not memory_ok: status="FAIL_NARROW_SCREEN"
   else: status="UNCERTAIN"
   out["cells"][key]["comparisons"]=out["cells"][key].get("comparisons",{})
   out["cells"][key]["comparisons"][m]={"speedup_per_seed":{str(s):by["adaptive_join_recompute"][s]/by[m][s] for s in by[m]},"mean_speedup":mean,"seed_bootstrap_95_ci":[lo,hi],"serialized_state_ratio":state_ratio,"peak_rss_ratio":rss_ratio,"memory_gate_pass":memory_ok,"status":status}
 (p/"analysis.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out,indent=2))
