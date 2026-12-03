#!/usr/bin/env python3
"""Deterministic fixtures for the partial 1989 path recognizer/proposer."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.marker_states import PATTERNS, propagate, propose_collisions


def build_path(pattern, marker, start, end, pad=0):
    graph={}; node=start; word=[]
    for label,inverse,star in pattern:
        word.extend([(label,inverse)] * (pad if star else 1))
    for i,(label,inverse) in enumerate(word):
        nxt=end if i==len(word)-1 else f"{marker}_n{i}"
        graph.setdefault(node,[]).append((label,inverse,nxt));node=nxt
    return graph


def merge(*graphs):
    out={}
    for g in graphs:
        for n,es in g.items():out.setdefault(n,[]).extend(es)
    return out


def main():
    # Five path shapes accept a concrete path, including D* with varied repetition.
    for name,pat in PATTERNS.items():
        for pad in (0,1,2):
            graph=build_path(pat,name,"origin","collision",pad=pad)
            accepted=propagate(graph,{name:"origin"})
            assert any(m==name and shape==name for m,shape,_ in accepted["collision"]),(name,pad,accepted)
    # Table 3 exact proposal pair set, including the shared Concretion/Relation pair.
    pairs=[("Elaboration","Elaboration",{"Double Elaboration"}),
           ("Elaboration","Ref",{"Elaboration"}),
           ("Ref","Ref",{"Reference Resolution"}),
           ("Constraint","View",{"View Application"}),
           ("Elaboration","Filler",{"Concretion","Relation Concretion"})]
    for a,b,want in pairs:
        ga=build_path(PATTERNS[a],"A","originA","joint",pad=0)
        gb=build_path(PATTERNS[b],"B","originB","joint",pad=0)
        accepted=propagate(merge(ga,gb),{"A":"originA","B":"originB"})
        got={x['suggestion_class'] for x in propose_collisions(accepted) if x['concept']=='joint'}
        assert got==want,(a,b,want,got,accepted)
    # Reconverging paths for one marker must not suppress a different marker's
    # accepted property or the resulting cross-marker collision proposal.
    reconverging={
        "originA":[("I",False,"x")],
        "x":[("S",False,"z"),("D",False,"y")],
        "y":[("S",False,"w")],
        "z":[("C",False,"joint")],
        "w":[("C",False,"joint")],
        "originB":[("I",False,"joint")],
    }
    accepted=propagate(reconverging,{"A":"originA","B":"originB"})
    shapes={(m,shape) for m,shape,_ in accepted['joint']}
    assert ('A','Elaboration') in shapes and ('B','Ref') in shapes,shapes
    got={x['suggestion_class'] for x in propose_collisions(accepted) if x['concept']=='joint'}
    assert 'Elaboration' in got,got
    print(f"PASS: {len(PATTERNS)*3} path-half fixtures (D* repetitions 0/1/2); {len(pairs)} Table 3 pair fixtures; reconvergent-marker fixture")
    print("LIMIT: validates path-shape recognition/proposal only; no KODIAK semantics or agenda acceptance")

if __name__=='__main__':main()
