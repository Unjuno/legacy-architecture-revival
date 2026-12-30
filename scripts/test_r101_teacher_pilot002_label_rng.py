#!/usr/bin/env python3
"""Data-free parity check for label RNG generation and independent replay."""
from __future__ import annotations
import numpy as np
from experiments.r101_teacher_pilot002.label_inputs import STRATA, label_graph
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


def main():
    for program_seed,data_seed in ((404,40401),(505,50501),(606,60601)):
        program,graph,metadata,_=fixture(program_seed)
        gen=np.random.Generator(np.random.PCG64(data_seed+1_000_000))
        audit=np.random.Generator(np.random.PCG64(data_seed+1_000_000))
        for index in range(3):
            gid=f'p{program_seed}_fit_{index:05d}'
            graph_row={'graph_id':gid,**graph}
            actual=label_graph(graph_row,metadata,program,gen)
            expected=replay_label_queries(graph['edges'],metadata,program,gid,audit)
            assert actual==expected,(program_seed,index)
    print('PASS: label RNG replay matched 9 sequential in-memory graph fixtures')


if __name__=='__main__':main()
