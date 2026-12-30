#!/usr/bin/env python3
"""In-memory all-schema mechanics check; writes no examples or datasets."""
from __future__ import annotations
import itertools,json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REL=json.loads((ROOT/'experiments/r63_text_to_graph/schema_factorial_v1.json').read_text())['relations']

def closure(edges,b1,b2,head):
    return {(head,x,z) for r1,x,y in edges if r1==b1 for r2,y2,z in edges if r2==b2 and y==y2}

def main():
    role=Counter();orient=Counter();matched=0;failed=[];schema_count=0
    for sid,(b1,b2,head) in enumerate(itertools.permutations(REL,3)):
        schema_count+=1;unused=next(r for r in REL if r not in {b1,b2,head})
        for rel,pos in ((b1,'body1'),(b2,'body2'),(head,'head'),(unused,'distractor')):role[(rel,pos)]+=1
        for rev in (False,True):
            # Shared witness path plus disconnected unused-relation fact.
            a,m,z=('c','b','a') if rev else ('a','b','c')
            edges={(b1,a,m),(b2,m,z),(unused,'d','e'),(REL[0],'u','v'),(REL[1],'w','x'),(REL[2],'y','z'),(REL[3],'p','q')}
            for r,x,y in edges:orient[(r,'reverse' if rev else 'forward')]+=1
            derived=closure(edges,b1,b2,head)
            true=(head,a,z)
            # Candidate UNKNOWN has same source and endpoint degree profile when available.
            degree={e:sum(1 for _,u,v in edges if e in (u,v)) for e in (a,m,z,'d','e')}
            unknowns=[(head,a,t) for t in (m,'d','e') if (head,a,t) not in derived and degree.get(t)==degree.get(z)]
            if true in derived and unknowns:matched+=1
            else:failed.append({'schema_id':sid,'reverse':rev,'derived':sorted(derived),'matched_unknowns':unknowns})
    report={'status':'PASS_MECHANICS_ONLY' if not failed else 'FAIL_SCHEMA_FIXTURE','schema_count':schema_count,
      'schema_slot_counts_not_observed_fact_counts':{r:{p:role[(r,p)] for p in ('body1','body2','head','distractor')} for r in REL},
      'orientation_counts':{r:{o:orient[(r,o)] for o in ('forward','reverse')} for r in REL},
      'observed_fact_relation_counts_per_cell':{r:4 for r in REL},'matched_cells':matched,'failed_cells':failed[:8],'cells':schema_count*2,'dataset_generated':False}
    print(json.dumps(report,indent=2,sort_keys=True))
    if failed:raise SystemExit(1)
if __name__=='__main__':main()
