#!/usr/bin/env python3
"""Independent R6b output audit using direct scans over archived WME records."""
import hashlib,json,sys
from collections import defaultdict
from pathlib import Path

def canon(x): return json.dumps(x,sort_keys=True,separators=(",",":"))
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def direct_gold(rules,facts):
 ordered=[facts[i] for i in sorted(facts)]; by_pred={}
 for fact in ordered: by_pred.setdefault(fact["pred"],[]).append(fact)
 out={}
 for rule in rules:
  matches=set()
  def visit(remaining,env,chosen):
   if not remaining: matches.add(tuple(chosen[i] for i in range(len(rule["conditions"])))); return
   pos=remaining[0]; cond=rule["conditions"][pos]
   for fact in by_pred.get(cond["pred"],()):
    e=dict(env); ok=True
    for term,val in zip(cond["args"],fact["args"]):
     if isinstance(term,int):
      if term!=val: ok=False; break
     elif term in e and e[term]!=val: ok=False; break
     else: e[term]=val
    if ok:
     c=dict(chosen); c[pos]=fact["fid"]
     visit(remaining[1:],e,c)
  visit(list(range(len(rule["conditions"]))),{}, {})
  out[str(rule["rid"])]=[list(t) for t in sorted(matches)]
 return out

def main(root):
 root=Path(root); cfg=json.loads((root/"config.json").read_text())
 raw=[json.loads(x) for x in (root/"raw_updates.jsonl").read_text().splitlines()]
 raw_bykey=defaultdict(list)
 for row in raw: raw_bykey[(row["scale"],row["regime"],row["seed"],row["event_index"])].append(row)
 summary=json.loads((root/"summary.json").read_text())
 preds={}
 for line in (root/"predictions.jsonl").read_text().splitlines():
  x=json.loads(line); key=(x["scale"],x["regime"],x["seed"],x["event_index"])
  if key in preds: raise AssertionError(f"duplicate saved prediction {key}")
  preds[key]=x["prediction"]
 scales=cfg["scales"]; regimes=cfg["regimes"]; seeds=cfg["seeds"]; repeats=cfg["repeats"]
 expected_cells=len(scales)*len(regimes)*len(seeds)
 assert len(summary)==expected_cells*repeats*3,("summary",len(summary))
 assert len(raw)==expected_cells*repeats*3*cfg["events"],("raw",len(raw))
 assert len(preds)==expected_cells*(cfg["events"]+1),("predictions",len(preds))
 mismatches=[]; join_gain_checks=0
 for scale in scales:
  for regime in regimes:
   for seed in seeds:
    path=root/f"workload_{scale}_{regime}_seed{seed}.json"; d=json.loads(path.read_text()); rules=d["rules"]
    facts={f["fid"]:f for f in d["initial"]}
    expected=direct_gold(rules,facts); saved=preds[(scale,regime,seed,-1)]
    if saved!=expected: mismatches.append((scale,regime,seed,"initial"))
    expected_hash=digest(expected)
    for rec in summary:
     if (rec["scale"],rec["regime"],rec["seed"])==(scale,regime,seed) and rec["initial_prediction_sha256"]!=expected_hash:
      mismatches.append((scale,regime,seed,rec["method"],rec["repeat"],"initial hash"))
    for i,event in enumerate(d["events"]):
     before_count=sum(len(v) for v in expected.values())
     f=event["fact"]
     if event["op"]=="insert":
      assert f["fid"] not in facts; facts[f["fid"]]=f
     else:
      assert f["fid"] in facts and facts[f["fid"]]==f; del facts[f["fid"]]
     expected=direct_gold(rules,facts); expected_hash=digest(expected)
     if preds[(scale,regime,seed,i)]!=expected: mismatches.append((scale,regime,seed,i,"saved prediction"))
     if regime=="join_completing" and event["op"]=="insert":
      now=sum(len(v) for v in expected.values())
      if now<=before_count: mismatches.append((scale,regime,seed,i,"witness not activating"))
      else: join_gain_checks+=1
     rs=raw_bykey[(scale,regime,seed,i)]
     if len(rs)!=repeats*3: mismatches.append((scale,regime,seed,i,"row count"))
     if any(x["prediction_sha256"]!=expected_hash for x in rs): mismatches.append((scale,regime,seed,i,"method/repeat hash"))
 if mismatches: raise SystemExit(f"R6B_AUDIT_FAIL {len(mismatches)}; first={mismatches[0]}")
 mem=json.loads((root/"memory_metrics.json").read_text())
 assert len(mem)==expected_cells*3,("memory rows",len(mem))
 print(json.dumps({"status":"R6B_INDEPENDENT_AUDIT_PASS","cells":expected_cells,"methods":3,"repeats":repeats,"all_method_update_predictions_audited":len(raw),"unique_predictions_directly_verified":len(preds),"join_completion_insertions_verified":join_gain_checks,"mismatches":0,"memory_rows":len(mem)},indent=2))
if __name__=="__main__": main(sys.argv[1])
