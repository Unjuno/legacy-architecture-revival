"""Post hoc enumeration of all four-answer continuations of observed prefixes."""
from pathlib import Path
import sys
import json
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
cols = m.outcome_table(cat)[2].T.copy()
report = {}
for seed in range(16401,16404):
    differences = []
    for line in open(Path(sys.argv[1])/f'{seed}.jsonl'):
        r = json.loads(line)
        q,y = np.array(r['H']['trace']).T
        loss = (cols[q]!=y[:,None]).sum(0,dtype=np.uint8)
        ids = np.sort(r['H']['top'])
        votes = cols[:,ids].sum(1,dtype=np.int32)
        def visit(cost,path):
            if len(path)==4:
                s = int(ids[cost[ids].argmin()])
                f = int(cost.argmin())
                if s!=f:
                    differences.append([r['key'],path,s,f])
                return
            a,b = ids[cost[ids].argsort(kind='stable')[:2]]
            opts = np.flatnonzero(cols[:,a]!=cols[:,b])
            w = int(opts[(votes[opts]*(16-votes[opts])).argmax()])
            for ans in (0,1):
                visit(cost+(cols[w]^ans),path+[[w,ans]])
        visit(loss,[])
    report[seed] = dict(different=len(differences),prefixes=len(set(d[0] for d in differences)),
                        witness=differences[:1])
print(json.dumps(report,indent=2))
