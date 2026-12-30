from r837 import witness, Path, sys, json
from check_r835 import replay, arms, np, median, describe, contrast

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'r837.jsonl').read_text().splitlines()))
keys = [(s,i,32) for s in range(83701,83717) for i in range(3)]
for r,key in zip(rows,keys,strict=True):
    assert (r['seed'],r['i'],r['n'])==key
    before,after = replay(*key,source=witness)
    q = witness(*key[:2])[2]
    j = q.index((386,'Reference Resolution'))
    assert before[j]==bool(key[0]%2) and before[j]!=after[j]
    assert r['before']==before and r['answers']==dict.fromkeys(arms,after)
    assert all(len(r['ns'][a])==5 and min(r['ns'][a])>0 for a in arms)
t = {a:np.array([median(r['ns'][a]) for r in rows]).reshape(16,3) for a in arms}
setup = np.array([r['setup_ns'] for r in rows]).reshape(16,3)
out = dict(target_flips=len(rows),ns={a:describe(x) for a,x in t.items()},
           mean_ns={a:x.mean() for a,x in t.items()},ratio=contrast(t['full'],t['cow']),
           with_setup=(setup+t['full']).mean()/(setup+t['cow']).mean())
with (root/'summary837.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
