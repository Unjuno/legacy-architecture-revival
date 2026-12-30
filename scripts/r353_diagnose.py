"""Post hoc uniform length-70 expectation and best possible acceptance refit."""
import json
from pathlib import Path
import sys
from r251_exact import count


def oracle(t,gold):
    # Product-state counts. Hold the generated transition function fixed.
    edges = [[5*t[2*i+b]+gold[2*j+b] for i in range(5) for j in range(5)] for b in (0,1)]
    v = [1]+[0]*24
    for _ in range(70):
        nxt = [0]*25
        for b in edges:
            for dest,n in zip(b,v):
                nxt[dest] += n
        v = nxt
    counts = [[0,0] for _ in range(5)]
    for pair,n in enumerate(v):
        counts[pair//5][(gold[10]>>(pair%5))&1] += n
    best = sum(map(max,counts))
    mask = sum((yes>no)<<k for k,(no,yes) in enumerate(counts))
    assert best==count(list(t[:10])+[mask],gold,70)
    return best


rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==768
out = {}
for s in 'LC':
    total = {a:0 for a in 'BAGUK'}
    edges = masks = optimal = 0
    for r in rows:
        gold = r['gold'][0]+[r['gold'][1]]
        for a in total:
            t = bytes.fromhex(r[s][a]['model'])
            hits = count(t,gold,70)
            total[a] += hits
            if a=='A':
                edges += list(t[:10])==gold[:10]
                masks += t[10]==gold[10]
                refit = oracle(t,gold)
                assert hits<=refit<=2**70
                optimal += refit
    out[s] = dict(uniform={a:v/(768*2**70) for a,v in total.items()},
                  direct_graph_matches=edges,direct_mask_matches=masks,
                  direct_oracle_mask_accuracy=optimal/(768*2**70))
print(json.dumps(out,indent=2))
