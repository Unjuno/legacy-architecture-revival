"""Reconstruct all R188, R196 or R197 shortlists and native predictions independently."""
import json, sys, random
from pathlib import Path
import multiprocessing as mp
import numpy as np
from prefix_replay import full_pool,check_pool,end,m,target_index,valid

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').open()))
logs = list(map(json.loads,(root/'acquired.jsonl').open()))
seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
first = rows[0]['key']//1000
steps = {18801:16,19601:8,19701:8,19801:8,20001:8,20101:8,20201:8,20301:8,20401:8,23201:4,23701:4}[first]
size = 320 if first==20401 else 256 if first>=19701 else 128
assert len(rows)==len(logs)==3*size
for cycle in (178,179,180,183,187)+tuple(range(188,min(first//100,205))):
    if cycle == 199:
        continue
    folder = Path(f'results/r{cycle}')
    if cycle == 203:
        for path in folder.glob("*.proposals"):
            seen.update(tuple(t) for t,_,_ in map(json.loads,path.open()))
    if cycle in (194,195):
        folder /= 'uniform'
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,(folder/'tasks.jsonl').open()))
with np.load('results/r181/train.npz') as train:
    seen.update(map(tuple,train['y'][:,:50].reshape(-1,10,5).argmax(2)))
if first in (23201,23701):
    if first==23701:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r232/tasks.jsonl')))
    for prior in ('r222/tasks','r228/runs'):
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,open(f'results/{prior}.jsonl')))
    for seed in range(22601,22604):
        seen.update(tuple(t) for t,_ in json.load(open(f'results/r226/{seed}.json'))['tasks'])
    for path in Path('results/r204').glob('*.proposals'):
        seen.update(tuple(t) for t,_,_ in map(json.loads,path.open()))
if first in (20301,20401):
    from five_targets import five_targets
    proposed = seen.copy()
    for block in range(3):
        seed = first+block
        stream = five_targets(seed, proposed)
        rng = random.Random(seed+700000000)
        accepted = []
        for t,a,keep in map(json.loads,(root/f'{seed}.proposals').open()):
            assert next(stream)==(tuple(t),a)
            assert valid[target_index[tuple(t)],a-1] and len(accepted)<320
            loops = sum(t[2*s:2*s+2].count(s) for s in range(5))
            odd = loops%2+bin(a).count('1')%2
            assert keep == (rng.random()<3**(-odd))
            if keep:
                accepted.append([t,a])
        assert len(accepted)==320
        assert accepted[:64]==json.loads((root/f'{seed}.panel').read_text())['gold']
        assert accepted[320-size:]==[r['gold'] for r in rows[block*size:(block+1)*size]]
panel = json.load(open('results/r152/panels.json'))['panel']
for r in rows:
    t,a = r['gold']
    assert tuple(t) not in seen and valid[target_index[tuple(t)],a-1]
    seen.add(tuple(t))


def run(block):
    seed = first+block
    tests = ([None]*size if first==20401 else
             list(map(json.loads,(root/f'{seed}.jsonl').open())))
    assert len(tests)==size
    out = []
    for i,test in enumerate(tests):
        key = seed*1000+i
        r,log = rows[size*block+i],logs[size*block+i]
        assert key==r['key']==log['key']
        if first!=20401:
            assert key==test['key']
        rng = random.Random(key)
        assert r['noise']==[int(rng.random()<.05) for _ in range(40+steps)]
        qs = panel+random.Random(key+1000000).sample([q for q in range(511) if q not in panel],32)[:16]
        assert r['trace']==[[q,m.accepts(*r['gold'],m.WORDS[q])^z] for q,z in zip(qs,r['noise'])]
        pool = full_pool(r)
        direct = check_pool(r,log,pool,0,steps)
        ids = [target_index[tuple(row[1:11])] for row in pool]
        q,y = np.array(r['trace']+log['trace']).T
        loss = (((pool[:,11]>>end[np.ix_(q,ids)])&1)!=y[:,None]).sum(0)
        order = [k for k in sorted(range(len(pool)),key=loss.__getitem__)[:16] if loss[k]<=loss.min()+12]
        assert order==log['ranks'] and loss[order].tolist()==log['errors']
        bank = bytes.fromhex(log['bank'])
        weights = [19**int(loss[order[-1]]-loss[j]) for j in order]
        assert len(bank)==306 and bank[0]==len(order)
        assert bank[1]==(2*weights[0]>sum(weights))
        assert not any(bank[2+19*len(order):])
        for j,k in enumerate(order):
            start = 2+19*j
            assert list(bank[start:start+11])==pool[k,1:].tolist()
            assert int.from_bytes(bank[start+11:start+19],'little')==weights[j]
        if first==20401:
            out.append(dict(key=key,D_exact=direct['exact']))
            continue
        train = ''.join(random.Random(key+400000000).choices('ab',k=256*70))
        rng = random.Random(key+500000000)
        testwords = ''.join(rng.choices('ab',k=64*70))
        words = [x[j:j+70] for x in (train,testwords) for j in range(0,len(x),70)]
        assert len(set(words))==320
        votes = np.array([[m.accepts(row[1:11],int(row[11]),w) for w in words]
                          for row in pool[order]],dtype=int)
        yes = np.array(weights)@votes
        labels = np.where(2*yes==sum(weights),votes[0],2*yes>sum(weights))
        diff = (votes[:,:256]!=labels[:256]).sum(1)
        if first>=19701 and bank[1]:
            assert log['mismatch'] is None
        else:
            assert diff.tolist()==log['mismatch']
        choice = diff.argmin()
        assert log['compiled']==pool[order[choice],1:].tolist()
        if bank[1]:
            assert choice==0 and not diff[0]
        arms = {19801:'DTBC',20001:'DTtAC',20101:'DTtAC',20201:'DTtAC',20301:'DTtAC',23201:'DTtAC',23701:'DIPAGC'}.get(first,'DTUC')
        order = rng.sample(arms,len(arms))
        assert [k for k,t in test['samples']]==sum((order[j:]+order[:j] for j in range(len(arms))),[])
        truth = np.array([m.accepts(*r['gold'],w) for w in words[256:]])
        v = log['compiled']
        rec = dict(key=key,dominant=bank[1],changed=int(choice!=0),n=len(weights),
                   D_exact=direct['exact'],C_exact=int(m.equivalent((v[:10],v[10]),r['gold'])),
                   disagreements=int(sum(labels[256:]!=votes[0,256:])))
        if first>=19701:
            # Earliest prefix where both extreme completions give the same labels.
            partial = np.zeros(64, dtype=np.int64)
            depths = np.ones(64,int) if bank[1] else np.zeros(64,int)
            for j,w in enumerate(weights):
                partial += w*votes[j,256:]
                if bank[1]:
                    assert j==0
                    break
                low = 2*partial-sum(weights)
                high = low+2*sum(weights[j+1:])
                fallback = votes[0,256:]
                left = np.where(low==0,fallback,low>0)
                right = np.where(high==0,fallback,high>0)
                depths[(depths==0)&(left==right)] = j+1
                if np.array_equal(left,right):
                    assert np.array_equal(left,labels[256:])
                    break
            rec['prefix'] = j+1
            if first==19801:
                assert depths.min()>=1 and depths.max()==j+1
                rec['depths'] = depths.tolist()
        for k,pred in zip(arms,[votes[0]]+[labels]*(len(arms)-2)+[votes[choice]]):
            assert pred[256:].astype(int).tolist()==test['outputs'][k]
            times = [t/16 for arm,t in test['samples'] if arm==k]
            assert len(times)==len(arms) and min(times)>0
            rec[k] = [np.mean(pred[256:]==truth),np.mean(times)]
        out.append(rec)
    return out


with mp.get_context('fork').Pool(3) as workers:
    blocks = workers.map(run,range(3))
with (root/'scores.jsonl').open('x') as fh:
    for records in blocks:
        for rec in records:
            print(json.dumps(rec),file=fh)
