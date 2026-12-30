"""Independent OR verifier and finite missing-information bound."""
from collections import defaultdict
from itertools import combinations
from r839 import Path,sys,json,np,random,arms,triples,pairs,families


def target(x):
    return list(x)+[int(sum(x[j] for j in range(10) if i in pairs[j])>=2)
                    for i in range(5)]


def answer(bits):
    enabled = {p for p,b in zip(pairs,bits,strict=True) if b}
    return {i for i,t in enumerate(triples) if any(p in enabled for p in combinations(t,2))}


def check(root):
    groups = families()
    rows = iter(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    meta = json.loads((root/'meta.json').read_text())
    assert meta['k']==2
    blocks = defaultdict(list)
    for g in groups[21:]:
        for x in g:
            for j in range(10):
                blocks[j,x[:j]+x[j+1:]].append((1/(120*len(g)),answer(target(x))))
    ambiguous = [v for v in blocks.values() if len(v)==2]
    assert all(len(v)<=2 for v in blocks.values())
    out = dict(ambiguous=len(ambiguous),
               exact_ceiling=1-sum(min(a,b) for (a,_),(b,_) in ambiguous),
               hit_ceiling=1-sum(min(a,b)*len(u^v)/35 for (a,u),(b,v) in ambiguous))
    stats = defaultdict(list)
    costs = defaultdict(list)
    transitions = defaultdict(lambda:[0,0,0])
    for seed in range(83901,83906):
        rng = random.Random(seed)
        for family,g in enumerate(groups[21:],21):
            scores = defaultdict(list)
            for x in g:
                r = next(rows)
                j,coin = rng.randrange(10),rng.randrange(2)
                assert [r[k] for k in ('seed','family','x','j','coin')]==[seed,family,list(x),j,coin]
                gold = target(x)
                ref = answer(gold)
                base = set(r['fit'][1])^ref
                for a in rng.sample(arms,len(arms)):
                    b,h,t = r[a]
                    assert sorted(answer(b))==h and len(t)==3 and min(t)>0
                    assert all(b[i]==x[i] for i in range(10) if i!=j)
                    if a!='direct':
                        assert b==target(b[:10])
                    if a in ('extra','gold'):
                        assert b==gold
                    if a=='partial':
                        assert b[j]==r['direct'][0][j]
                    if a in ('fit','random'):
                        assert b[j]==(coin if a=='random' else meta['majority'])
                    err = set(h)^ref
                    scores[a].append([b==gold,1-len(err)/35,sum(b),b[j]==x[j]])
                    costs[a].append(t+[sum(t)])
                    for i,n in enumerate((len(base-err),len(err-base),35-len(base^err))):
                        transitions[a][i] += n
            for a in arms:
                stats[a].append(np.mean(scores[a],axis=0))
    assert next(rows,None) is None
    for a in arms:
        out[a] = dict(metrics=np.mean(stats[a],axis=0).tolist(),vs_fit=transitions[a],
                      ns=np.percentile(costs[a],[0,50,100],axis=0).tolist())
    d = (np.array(stats['direct'])-np.array(stats['fit']))[:,1].reshape(5,12)
    rng = np.random.default_rng(839)
    boot = d[rng.integers(5,size=(10000,5,1)),rng.integers(12,size=(10000,1,12))].mean((1,2))
    lo,hi = np.percentile(boot,[2.5,97.5])
    out['contrast'] = [d.mean(),lo,hi,'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN']
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
