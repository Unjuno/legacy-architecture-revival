#!/usr/bin/env python3
"""Deterministic fixtures for the partial 1989 path recognizer/proposer."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.marker_states import ACCEPT, PATTERNS, TRANSITIONS, collision_pair_counts, propagate, propose_collisions


def build_path(pattern, marker, start, end, pad=0):
    graph={}; node=start; word=[]
    for label,inverse in pattern:
        star=label.endswith('*')
        word.extend([(label.rstrip('*'),inverse)] * (pad if star else 1))
    for i,(label,inverse) in enumerate(word):
        nxt=end if i==len(word)-1 else f"{marker}_n{i}"
        graph.setdefault(node,[]).append((label,inverse,nxt));node=nxt
    return graph


def merge(*graphs):
    out={}
    for g in graphs:
        for n,es in g.items():out.setdefault(n,[]).extend(es)
    return out


def accepts_word(word):
    """Run the Figure 8 DFA directly over a link-shape word."""
    from experiments.faustus_minimal.marker_states import START
    state=_run_state(word)
    return state in ACCEPT


def _run_state(word):
    from experiments.faustus_minimal.marker_states import START
    state=START
    for edge in word:
        state=TRANSITIONS.get((state,edge))
        if state is None:
            return None
    return state


def table2_accepts(name, word):
    """Independent recognizer for the five Table 2 path-half languages."""
    d=("D",False); i=("I",False); s=("S",False); c=("C",False)
    f_inv=("F",True); s_inv=("S",True); c_inv=("C",True); v=("V",False)
    if name=="Elaboration":
        if len(word)<3 or word[0]!=i:return False
        j=1
        while j<len(word) and word[j]==d:j+=1
        if j>=len(word) or word[j]!=s:return False
        j+=1
        if j>=len(word) or word[j]!=c:return False
        return all(x==d for x in word[j+1:])
    if name=="Ref":return len(word)>=1 and word[0]==i and all(x==d for x in word[1:])
    if name=="Filler":return len(word)>=3 and word[:3]==(f_inv,s_inv,i) and all(x==d for x in word[3:])
    if name=="View":
        try:k=word.index(v)
        except ValueError:return False
        return k>=1 and word[0]==i and word[-1]==c_inv and all(x==d for x in word[1:k]) and all(x==d for x in word[k+1:-1])
    if name=="Constraint":return len(word)>=2 and word[0]==i and word[-1]==s and all(x==d for x in word[1:-1])
    raise AssertionError(name)


def main():
    # Five path shapes accept a concrete path, including D* with varied repetition.
    for name,pat in PATTERNS.items():
        for pad in (0,1,2):
            graph=build_path(pat,name,"origin","collision",pad=pad)
            accepted=propagate(graph,{name:"origin"})
            assert any(m==name and shape==name for m,shape,_ in accepted["collision"]),(name,pad,accepted)
    # Exhaustively compare the combined DFA with independent Table 2 matchers
    # for every word of length <= 7 over the eight directed primitive labels.
    # This is a bounded mechanics check, not a proof over arbitrary lengths.
    alphabet=[("I",False),("D",False),("S",False),("C",False),("F",True),("S",True),("V",False),("C",True)]
    from itertools import product
    for length in range(8):
        for word in product(alphabet,repeat=length):
            terminal=_run_state(word)
            recognized=set(ACCEPT.get(terminal,()))
            expected={name for name in PATTERNS if table2_accepts(name,word)}
            assert recognized==expected,(word,recognized,expected)
    # Each valid example must reject all single-edge substitutions/deletions
    # and non-accepting one-edge extensions that are not in the language.
    for name,pat in PATTERNS.items():
        word=[]
        for label,inverse in pat:
            if label.endswith("*"):continue
            word.append((label,inverse))
        assert table2_accepts(name,tuple(word)) and accepts_word(word)
        for index in range(len(word)):
            malformed=word[:index]+word[index+1:]
            assert not table2_accepts(name,tuple(malformed)),(name,malformed)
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
        accepted=propagate(merge(gb,ga),{"B":"originB","A":"originA"})
        reverse={x['suggestion_class'] for x in propose_collisions(accepted) if x['concept']=='joint'}
        assert reverse==want,("reversed",a,b,want,reverse)
    # Section 8.2 requires checking only marker properties that pair in Table 3.
    mixed={"c":[("m1","Elaboration",("o1","x")),("m2","Ref",("o2","x")),
                ("m3","Constraint",("o3","x")),("m4","View",("o4","x")),
                ("m5","Filler",("o5","x"))]}
    counts=collision_pair_counts(mixed)["c"]
    assert counts=={"naive_all_pairs":10,"table3_compatible_pairs":3},counts
    proposals=propose_collisions(mixed)
    assert {x['suggestion_class'] for x in proposals}=={"Elaboration","View Application","Concretion","Relation Concretion"}
    assert len(proposals)==4 and all(x['shape_a'] != x['shape_b'] for x in proposals)
    # The combined recognizer transcribed from Figure 8 has exactly nine states.
    expected={
        (0,("I",False)):1,(0,("F",True)):6,(1,("D",False)):1,
        (1,("S",False)):2,(1,("V",False)):4,(2,("C",False)):3,
        (3,("D",False)):3,(4,("D",False)):4,(4,("C",True)):5,
        (6,("S",True)):7,(7,("I",False)):8,(8,("D",False)):8,
    }
    assert TRANSITIONS==expected
    assert set(range(9)) == {src for src, _ in TRANSITIONS} | {dst for dst in TRANSITIONS.values()}
    assert ACCEPT == {1:("Ref",),2:("Constraint",),3:("Elaboration",),5:("View",),8:("Filler",)}
    # An outgoing graph edge outside the recognizer must not propagate a marker.
    deadend={"o":[("I",False,"ref")],"ref":[("X",False,"bad")]}
    acc=propagate(deadend,{"m":"o"})
    assert "ref" in acc and "bad" not in acc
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
    print(f"PASS: nine-state Figure 8 topology; {len(PATTERNS)*3} path-half fixtures (D* repetitions 0/1/2); exhaustive Table 2/DFA agreement for all words of length 0..7 over {len(alphabet)} directed link labels; {len(pairs)} Table 3 pair fixtures in both marker orders; dead-end and reconvergent-marker fixtures")
    print("LIMIT: validates path-shape recognition/proposal only; no KODIAK semantics or agenda acceptance")

if __name__=='__main__':main()
