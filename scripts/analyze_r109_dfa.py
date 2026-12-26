#!/usr/bin/env python3
"""Paired structure-level bootstrap for archived R109 pilot metrics."""
import json,random,sys
from pathlib import Path
m=json.loads(Path(sys.argv[1]).read_text()); base={r['id']:int(r['equiv']) for r in m['enumeration']['rows']}; ids=[r['id'] for r in m['seeds']['11']['rows']]
assert set(ids)==set(base)
out={'test_n':len(ids),'bootstrap_replicates':10000,'interval':'two-sided percentile 95%, test DFA resampled as paired unit','baseline_equivalent':sum(base.values()),'seeds':{}}
for seed,block in m['seeds'].items():
 model={r['id']:int(r['equivalent']) for r in block['rows']}; ds=[model[i]-base[i] for i in ids]; rng=random.Random(7000+int(seed)); vals=[]
 for _ in range(10000): vals.append(sum(ds[rng.randrange(len(ds))] for _ in ids)/len(ids))
 vals.sort(); out['seeds'][seed]={'model_equivalent':sum(model.values()),'paired_delta_pp':100*sum(ds)/len(ds),'ci95_pp':[100*vals[249],100*vals[9749]],'model_valid':block['valid'],'model_observed_fit':block['observed_fit'],'baseline_all_valid':sum(r['valid'] for r in m['enumeration']['rows'])}
print(json.dumps(out,indent=2))
