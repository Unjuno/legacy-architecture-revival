#!/usr/bin/env python3
"""Independent verifier for archived R11 synthetic mechanism inputs."""
from __future__ import annotations
import argparse, json
from pathlib import Path

VECTORS={"north":(0,-1),"south":(0,1),"east":(1,0),"west":(-1,0)}
TRAIN=("The {x} is one cell {d} of the {y}.","The {x} sits {d} from the {y}.","The {x} is positioned {d} relative to the {y}.","The {x} lies immediately {d} of the {y}.","The {x} is directly to the {d} of the {y}.","The {x} is a single step {d} from the {y}.","The {x} is located immediately {d} from the {y}.","The {x} stands on the {d} side of the {y}.")
VALID=("The {x} has a position {d} of the {y}.","The {x} is on the {d}-facing side of the {y}.","The {x} sits at a point {d} from the {y}.","The {x} is placed to the {d} of the {y}.")
TEST=("The {x} lies {d}ward of the {y}.","The {x} lies on a compass bearing {d} from the {y}.","The {x} occupies the location {d} of the {y}.","The {x} sits at compass point {d} relative to the {y}.")

def path(coords,src,dst):
    # Independent set-based frontier solver, separate from producer predecessor queue.
    frontier={src};seen={src};routes={src:()}; adj={n:[] for n in coords}
    for a,pa in coords.items():
        for b,pb in coords.items():
            if a==b:continue
            delta=(pb[0]-pa[0],pb[1]-pa[1])
            for d,v in VECTORS.items():
                if delta==v:adj[a].append((b,d))
    while frontier:
        nxt=set()
        for node in sorted(frontier):
            if node==dst:return list(routes[node])
            for other,d in sorted(adj[node]):
                if other not in seen:
                    seen.add(other);routes[other]=routes[node]+(d,);nxt.add(other)
        frontier=nxt
    raise ValueError("disconnected")

def verify_story(s,split,seed,sid):
    errors=[]
    if (s.get('split'),s.get('seed'),s.get('story_id'))!=(split,seed,sid):errors.append('metadata')
    coords=s.get('coordinates',{}); names=set(coords)
    if not 5<=len(names)<=7 or len({tuple(p) for p in coords.values()})!=len(coords):errors.append('coordinates')
    degree={n:0 for n in names}
    for a,pa in coords.items():
        for b,pb in coords.items():
            if a<b and abs(pa[0]-pb[0])+abs(pa[1]-pb[1])==1:degree[a]+=1;degree[b]+=1
    if sum(degree.values())//2!=len(names)-1:errors.append('tree_edges')
    facts=s.get('facts',[]); edges=set(); byrel={}
    fam={'train':None,'validation':VALID,'test':TEST}[split]
    for f in facts:
        a,b,d=f.get('subject'),f.get('object'),f.get('direction')
        if a not in names or b not in names or a==b or d not in VECTORS:errors.append('fact_fields');continue
        pa,pb=coords[a],coords[b]
        if (pa[0]-pb[0],pa[1]-pb[1])!=VECTORS[d]:errors.append('fact_geometry')
        if split=='train':
            tid=f.get('template_id'); expected_tid=-1 if tid==-1 else tid
            if tid not in range(-1,8):errors.append('train_template_id');continue
            expected=(f"The {a} is {d} of the {b}." if tid==-1 else TRAIN[tid].format(x=a,d=d,y=b))
        else:
            if f.get('template_id')!=sid%len(fam):errors.append('template_id')
            expected=fam[sid%len(fam)].format(x=a,d=d,y=b)
        if f.get('text')!=expected:errors.append('fact_surface')
        edges.add(tuple(sorted((a,b))));byrel[(a,d,b)]=byrel.get((a,d,b),0)+1
        if split=='train':
            grp='B_and_C' if f['template_id']==-1 else 'C_only'
            if f.get('training_group')!=grp:errors.append('training_group')
    if len(edges)!=len(names)-1:errors.append('fact_tree_coverage')
    expected_mult=9 if split=='train' else 1
    if len(facts)!=(len(names)-1)*2*expected_mult:errors.append('fact_count')
    qs=s.get('queries',[]); want=len(names)*(len(names)-1)
    if len(qs)!=want:errors.append('query_count')
    seen=set()
    for q in qs:
        a,b=q.get('source'),q.get('target');key=(a,b)
        if a not in names or b not in names or a==b or key in seen:errors.append('query_identity');continue
        seen.add(key)
        if q.get('gold')!=path(coords,a,b):errors.append('query_gold')
    if len(seen)!=want:errors.append('query_coverage')
    return errors

def main():
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--train-seed',type=int,default=2026120401);p.add_argument('--train-count',type=int,default=1200);p.add_argument('--validation-seed',type=int,default=2026120402);p.add_argument('--validation-count',type=int,default=400);a=p.parse_args();errs=[];totals={}
    spec={'train':(a.train_seed,a.train_count),'validation':(a.validation_seed,a.validation_count)}
    # Verifier deliberately refuses a test path in this validation-only cycle.
    if (a.run/'test.jsonl').exists():errs.append('unexpected_test_member')
    for split,(seed,count) in spec.items():
        rows=[json.loads(x) for x in (a.run/f'{split}.jsonl').read_text().splitlines()]
        if len(rows)!=count:errs.append(split+'_story_count')
        for sid,s in enumerate(rows):errs.extend(f'{split}:{sid}:{e}' for e in verify_story(s,split,seed,sid))
        totals[split]={'stories':len(rows),'facts':sum(len(x['facts']) for x in rows),'queries':sum(len(x['queries']) for x in rows)}
    report={'status':'PASS' if not errs else 'FAIL','error_count':len(errs),'errors':errs[:100], 'totals':totals,'test_member_present':(a.run/'test.jsonl').exists()}
    (a.run/'mechanics_verification.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True));raise SystemExit(bool(errs))
if __name__=='__main__':main()
