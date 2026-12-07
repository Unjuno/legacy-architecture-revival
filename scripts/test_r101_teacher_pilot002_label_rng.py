#!/usr/bin/env python3
"""Data-free parity check for label RNG generation and independent replay."""
from __future__ import annotations
import numpy as np
from experiments.r101_teacher_pilot002.label_inputs import STRATA, closure_depth
from scripts.audit_r101_teacher_pilot002_data import replay_label_queries
from scripts.audit_r101_teacher_pilot002_mechanics import _seeded_relation_path


def fixture(seed):
    rng=np.random.Generator(np.random.PCG64(seed));rules=[];rule_map={}
    for head in range(4,8):
        body=(head-4, (head-4+1)%4) if head==4 else (head-1,(head-4+1)%4)
        rules.append({'body':list(body),'head':head});rule_map[head]=body
    program={'program_seed':seed,'rules':rules}
    edges=[];endpoints={}
    # Each depth cell receives a disjoint exact-length chain under its rule.
    cursor=0
    for head,depth in STRATA:
        path=_seeded_relation_path(head,depth,rule_map)
        nodes=list(range(cursor,cursor+len(path)+1));cursor+=len(path)+1
        edges.extend([[nodes[i],rel,nodes[i+1]] for i,rel in enumerate(path)])
        endpoints[f'{head}:{depth}']=[nodes[0],nodes[-1]]
    # Add unrelated base-relation filler only; it cannot create derived facts.
    for rel in range(4):
        edges.extend([[50+rel,rel,54+rel],[54+rel,rel,50+rel]])
    return program,{'nodes':64,'edges':sorted(edges)},{'endpoints':endpoints},rng


def generated(edges,metadata,program,graph_id,rng):
    rules={tuple(map(int,r['body'])):int(r['head']) for r in program['rules']}
    closure=closure_depth(edges,rules);queries=[];targets=[];strata=[]
    used={h:set() for h in range(4,8)}
    for head,depth in STRATA:
        src,dst=metadata['endpoints'][f'{head}:{depth}']
        domain=[(s,t) for s in range(64) for t in range(64)
                if s!=t and (s,head,t) not in closure and (s,t) not in used[head]]
        neg=domain[int(rng.integers(0,len(domain)))];used[head].add(neg)
        queries.extend([{'source':src,'relation':head,'target':dst,'positive':True,'stratum':[head,depth]},
                        {'source':neg[0],'relation':head,'target':neg[1],'positive':False,'stratum':[head,depth]}])
    rng.shuffle(queries)
    for qi,q in enumerate(queries):
        qid=f'q{qi:02d}';targets.append({'query_id':qid,'answer':bool(q.pop('positive'))})
        strata.append({'query_id':qid,'stratum':q.pop('stratum')});queries[qi]={'query_id':qid,**q}
    return ({'graph_id':graph_id,'nodes':64,'edges':edges,'queries':queries},
            {'graph_id':graph_id,'targets':targets},{'graph_id':graph_id,'strata':strata})


def main():
    for program_seed,data_seed in ((404,40401),(505,50501),(606,60601)):
        program,graph,metadata,_=fixture(program_seed)
        gen=np.random.Generator(np.random.PCG64(data_seed+1_000_000))
        audit=np.random.Generator(np.random.PCG64(data_seed+1_000_000))
        for index in range(3):
            gid=f'p{program_seed}_fit_{index:05d}'
            actual=generated(graph['edges'],metadata,program,gid,gen)
            expected=replay_label_queries(graph['edges'],metadata,program,gid,audit)
            assert actual==expected,(program_seed,index)
    print('PASS: label RNG replay matched 9 sequential in-memory graph fixtures')


if __name__=='__main__':main()
