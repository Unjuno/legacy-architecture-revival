#!/usr/bin/env python3
"""Independent audit of R63 draft factorial graph cases; writes no data."""
from __future__ import annotations
import itertools,json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PREDICATES=json.loads((ROOT/'experiments/r63_text_to_graph/schema_factorial_v1.json').read_text())['relations']

def independent_case(schema_no,backward):
    p1,p2,conclusion=list(itertools.permutations(PREDICATES,3))[schema_no]
    if backward:
        x,y,z='c','b','a'; u,v,w='f','e','d'; path='reverse'
    else:
        x,y,z='a','b','c';u,v,w='d','e','f';path='forward'
    facts=[(p1,x,y,'path1',path),(p2,y,z,'path2',path),
           (p1,u,v,'alternative_path1',path),(p2,v,w,'alternative_path2',path)]
    for k,pred in enumerate(PREDICATES):
        direct=(k%2==0) != backward
        s,t=(f'u{k}',f'v{k}') if direct else (f'v{k}',f'u{k}')
        facts.append((pred,s,t,'background','forward' if direct else 'reverse'))
    return p1,p2,conclusion,x,z,w,facts

def independently_derive(facts,p1,p2,head):
    known={(r,s,t) for r,s,t,*_ in facts}; result=set()
    for atom in known:
        if atom[0]!=p1:continue
        for second in known:
            if second[0]==p2 and atom[2]==second[1]:result.add((head,atom[1],second[2]))
    return result

def main():
    roles=Counter();dirs=Counter();bad=[];count=0
    for schema in range(24):
        for backward in (False,True):
            p1,p2,h,src,target,unknown_target,facts=independent_case(schema,backward)
            closure=independently_derive(facts,p1,p2,h)
            qs=[(h,src,target,'TRUE'),(h,src,unknown_target,'UNKNOWN')]
            for pred,a,b,label in qs:
                if ((pred,a,b) in closure)!=(label=='TRUE'):bad.append((schema,backward,label,pred,a,b))
            if qs[0][:2]!=qs[1][:2]:bad.append((schema,backward,'query_pair_mismatch'))
            count+=1
            for r,a,b,role,orientation in facts:
                roles[(r,role)]+=1;dirs[(r,orientation)]+=1
    role_names=('path1','path2','alternative_path1','alternative_path2','background')
    report={'status':'PASS_INDEPENDENT_DRAFT_AUDIT' if not bad else 'FAIL_INDEPENDENT_DRAFT_AUDIT',
      'cells':count,'matched_query_pairs':count,'mismatches':len(bad),'first_errors':bad[:5],
      'observed_role_counts':{r:{role:roles[(r,role)] for role in role_names} for r in PREDICATES},
      'semantic_orientation_counts':{r:{d:dirs[(r,d)] for d in ('forward','reverse')} for r in PREDICATES},
      'dataset_generated':False}
    print(json.dumps(report,indent=2,sort_keys=True))
    if bad:raise SystemExit(1)
if __name__=='__main__':main()
