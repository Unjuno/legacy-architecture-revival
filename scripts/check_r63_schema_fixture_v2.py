#!/usr/bin/env python3
"""Tagged-edge in-memory factorial audit; emits no dataset examples."""
from __future__ import annotations
import itertools,json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REL=json.loads((ROOT/'experiments/r63_text_to_graph/schema_factorial_v1.json').read_text())['relations']

def one_step(edges,b1,b2,head):
    out=set()
    for r1,x,y,*_ in edges:
        if r1!=b1:continue
        for r2,y2,z,*_ in edges:
            if r2==b2 and y==y2:out.add((head,x,z))
    return out

def main():
    slot=Counter();obs=Counter();orient=Counter();matched=0;bad=[]
    for sid,(b1,b2,head) in enumerate(itertools.permutations(REL,3)):
        unused=next(r for r in REL if r not in (b1,b2,head))
        for r,p in ((b1,'body1'),(b2,'body2'),(head,'head'),(unused,'unused')):slot[(r,p)]+=1
        for rev in (False,True):
            if not rev:
                a,m,c='a','b','c';d,e,f='d','e','f';tag='forward'
            else:
                a,m,c='c','b','a';d,e,f='f','e','d';tag='reverse'
            # Two independent valid paths plus background examples of each relation.
            edges=[(b1,a,m,'path1',tag),(b2,m,c,'path2',tag),
                   (b1,d,e,'alternative_path1',tag),(b2,e,f,'alternative_path2',tag)]
            for ix,r in enumerate(REL):
                u,v=(f'u{ix}',f'v{ix}') if not rev else (f'v{ix}',f'u{ix}')
                edges.append((r,u,v,'background',tag))
            derived=one_step(edges,b1,b2,head)
            deg_in=Counter(v for *_,u,v,role,direction in edges)
            deg_out=Counter(u for *_,u,v,role,direction in edges)
            positives=[(head,a,c)]
            unknowns=[(head,a,t) for t in (f,d,e) if (head,a,t) not in derived and deg_in[t]==deg_in[c] and deg_out[t]==deg_out[c]]
            if positives[0] in derived and unknowns:matched+=1
            else:bad.append({'schema':sid,'reverse':rev,'positives':positives,'matched_unknowns':unknowns,'derived':sorted(derived)})
            for r,x,y,role,direction in edges:
                obs[(r,role)]+=1;orient[(r,direction)]+=1
    report={'status':'PASS_TAGGED_SCHEMA_FIXTURE' if not bad else 'FAIL_TAGGED_SCHEMA_FIXTURE','schema_count':24,'cells':48,
      'theoretical_schema_slots':{r:{p:slot[(r,p)] for p in ('body1','body2','head','unused')} for r in REL},
      'observed_fact_counts_by_role':{r:{p:obs[(r,p)] for p in ('path1','path2','alternative_path1','alternative_path2','background')} for r in REL},
      'observed_fact_orientation_counts':{r:{p:orient[(r,p)] for p in ('forward','reverse')} for r in REL},
      'matched_true_unknown_cells':matched,'bad_cells':bad[:6],'data_generated':False}
    print(json.dumps(report,indent=2,sort_keys=True))
    if bad:raise SystemExit(1)
if __name__=='__main__':main()
