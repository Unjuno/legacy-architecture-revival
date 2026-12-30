import json,resource,sys
from pathlib import Path
from update_match import ReTeStyle,TreatStyle
from update_match_v2 import AdaptiveJoinRecompute
from run_update_benchmark import decode_workload
CLASSES={"rete_style":ReTeStyle,"treat_style":TreatStyle,"adaptive_join_recompute":AdaptiveJoinRecompute}
def snapshot(m,w):
 d={"rules":[{"rid":r.rid,"conditions":[{"pred":c.pred,"args":list(c.args)} for c in r.conditions]} for r in w.rules],"facts":[[f.fid,f.pred,list(f.args)] for f in sorted(m.facts.values(),key=lambda x:x.fid)],"index":{k:sorted(v) for k,v in sorted(m.index.items())}}
 if isinstance(m,AdaptiveJoinRecompute): d["argument_index"]={f"{k[0]}|{k[1]}|{k[2]}":sorted(v) for k,v in sorted(m.arg_index.items())}
 if isinstance(m,ReTeStyle):
  d["beta"]={str(k):[[list(t) for t in sorted(layer)] for layer in v] for k,v in sorted(m.beta.items())}; d["conflicts"]={str(k):[list(t) for t in sorted(v)] for k,v in sorted(m.conflicts.items())}
 elif isinstance(m,TreatStyle): d["conflicts"]={str(k):[list(t) for t in sorted(v)] for k,v in sorted(m.conflicts.items())}
 return len(json.dumps(d,sort_keys=True,separators=(",",":")).encode())
scale,regime,seed,method,path=sys.argv[1:]
w=decode_workload(path); m=CLASSES[method](w.rules,w.initial); m.result(); maxbytes=snapshot(m,w)
for op,f in w.events: m.update(op,f); m.result(); maxbytes=max(maxbytes,snapshot(m,w))
ru=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps({"scale":scale,"regime":regime,"seed":int(seed),"method":method,"max_serialized_state_bytes":maxbytes,"process_peak_rss_kib":ru.ru_maxrss},sort_keys=True))
