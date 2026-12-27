"""Reconstruct all R189 shortlists and native predictions independently."""
import json, sys, random
from pathlib import Path
import multiprocessing as mp
import numpy as np
from prefix_replay import full_pool,check_pool,end,m,target_index,valid

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').open()))
logs = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==len(logs)==384
seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
for cycle in (178,179,180,183,187,188):
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,open(f'results/r{cycle}/tasks.jsonl')))
with np.load('results/r181/train.npz') as train:
    seen.update(map(tuple,train['y'][:,:50].reshape(-1,10,5).argmax(2)))
panel = json.load(open('results/r152/panels.json'))['panel']
for r in rows:
    t,a = r['gold']
    assert tuple(t) not in seen and valid[target_index[tuple(t)],a-1]
    seen.add(tuple(t))


def run(block):
    records = []
    for i in range(128):
        pos = 128*block+i
        key = (18901+block)*1000+i
        r,log = rows[pos],logs[pos]
        assert key==r['key']==log['key']
        rng = random.Random(key)
        assert r['noise']==[int(rng.random()<.05) for _ in range(64)]
        qs = panel+random.Random(key+1000000).sample([q for q in range(511) if q not in panel],32)[:16]
        assert r['trace']==[[q,m.accepts(*r['gold'],m.WORDS[q])^z] for q,z in zip(qs,r['noise'])]
        pool = full_pool(r)
        import hashlib
        assert hashlib.sha256(pool.tobytes()).hexdigest()==log['digest']
        ids = [target_index[tuple(x[1:11])] for x in pool]
        votes = (pool[:,11,None]>>end[:,ids].T)&1
        loss = pool[:,0].astype(int)
        target = r['gold'][0]+[r['gold'][1]]
        rec = dict(key=key,included=bool((pool[:,1:]==target).all(1).any()))
        for n in (48,56,64):
            x = log[str(n)]
            assert len(x['trace'])==8
            for j,(word,y) in enumerate(x['trace'],n-8):
                top = loss.argsort(kind='stable')[:16]
                v = votes[top]
                count = v.sum(0,dtype=np.int64)
                assert word==np.argmax(np.where(v[0]!=v[1],count*(16-count),-1))
                assert y==m.accepts(*r['gold'],m.WORDS[word])^r['noise'][j]
                loss += votes[:,word]!=y
            k = int(loss.argmin())
            assert k==x['selected'] and pool[k,1:].tolist()==x['model']
            ties = int(sum(loss==loss[k]))
            assert ties==x['ties']
            def correct(idx):
                u = pool[idx,1:].tolist()
                assert m.equivalent((u[:10],u[10]),r['gold'])==(u==target)
                return int(u==target)
            rec[str(n)] = dict(ties=ties,D=correct(k))
            if n==64:
                continue
            chosen = k
            if ties>1:
                order = [a for a in loss.argsort(kind='stable')[:16] if loss[a]<=loss[k]+12]
                weights = np.array([19**int(loss[order[-1]]-loss[a]) for a in order])
                raw = ''.join(random.Random(key+400000000).choices('ab',k=256*71))
                pred = np.array([[m.accepts(pool[a,1:11],int(pool[a,11]),raw[z:z+71])
                                  for z in range(0,len(raw),71)] for a in order],int)
                yes = 2*(weights@pred)
                labels = np.where(yes==weights.sum(),pred[0],yes>weights.sum())
                mismatch = (pred!=labels).sum(1)
                chosen = int(order[mismatch.argmin()])
                assert mismatch.tolist()==x['mismatch'] and chosen==x['compiled']
            rec[str(n)]['C'] = correct(chosen)
        records.append(rec)
    return records


with mp.get_context('fork').Pool(3) as workers:
    blocks = workers.map(run,range(3))
with (root/'scores.jsonl').open('x') as fh:
    for records in blocks:
        for rec in records:
            print(json.dumps(rec),file=fh)
