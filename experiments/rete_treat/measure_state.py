from __future__ import annotations
import json,resource,sys
from pathlib import Path
from update_match import ReTeStyle,TreatStyle,RecomputeStyle
from run_update_benchmark import decode_workload

classes={"rete_style":ReTeStyle,"treat_style":TreatStyle,"indexed_recompute":RecomputeStyle}
def snap(m,w):
    data={"rules":[{"rid":r.rid,"conditions":[{"pred":c.pred,"args":list(c.args)} for c in r.conditions]} for r in w.rules],
          "facts":[[f.fid,f.pred,list(f.args)] for f in sorted(m.facts.values(),key=lambda x:x.fid)],
          "alpha_index":{k:sorted(v) for k,v in sorted(m.index.items())}}
    if isinstance(m,ReTeStyle):
        data["beta"]={str(k):[[list(t) for t in sorted(layer)] for layer in v] for k,v in sorted(m.beta.items())}
        data["conflicts"]={str(k):[list(t) for t in sorted(v)] for k,v in sorted(m.conflicts.items())}
    elif isinstance(m,TreatStyle):
        data["conflicts"]={str(k):[list(t) for t in sorted(v)] for k,v in sorted(m.conflicts.items())}
    return len(json.dumps(data,sort_keys=True,separators=(",",":" )).encode())

seed,method,path=sys.argv[1],sys.argv[2],sys.argv[3]
w=decode_workload(path); cls=classes[method]; m=cls(w.rules,w.initial); m.result()
maximum=snap(m,w)
for op,f in w.events:
    m.update(op,f); m.result(); maximum=max(maximum,snap(m,w))
ru=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps({"seed":int(seed),"method":method,"max_serialized_state_bytes":maximum,
                  "process_peak_rss_kib":ru.ru_maxrss,"platform":"Linux ru_maxrss KiB"},sort_keys=True))
