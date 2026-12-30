"""Replay R190 through R195 shortlists and native predictions independently."""
import json, sys, random
from pathlib import Path
import multiprocessing as mp
import numpy as np
from prefix_replay import full_pool,check_pool,end,m,target_index,valid

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').open()))
logs = list(map(json.loads,(root/'runs.jsonl').open()))

seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
seed0 = rows[0]["key"]//1000
assert seed0 in (19001,19101,19201,19301,19401,19501,20501,20601,20701,20801,20901,21001,21101,21201,21301,21401,21501,21601,21701,21801,21901,22101,22201)
size = 256 if seed0 in (21701,21801,21901,22101) else 512 if seed0==21601 else 320 if seed0 in (20501,20601) else 128
assert len(rows)==len(logs)==3*size
for cycle in (178,179,180,183,187,188,189) + tuple(range(190,seed0//100)):
    path = Path(f'results/r{cycle}')
    if cycle in (199,220):
        continue
    if cycle in (203,204,205,206):
        for file in path.glob('*.proposals'):
            seen.update(tuple(t) for t,_,_ in map(json.loads,file.open()))
    if cycle==208:
        path /= "frozen"
    if cycle in (194,195):
        path /= 'uniform'
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,(path/'tasks.jsonl').open()))
with np.load('results/r181/train.npz') as train:
    seen.update(map(tuple,train['y'][:,:50].reshape(-1,10,5).argmax(2)))
panel = json.load(open('results/r152/panels.json'))['panel']
if seed0 in (20501,20601):
    from five_targets import five_targets
    proposed = seen.copy()
    for b in range(3):
        stream = five_targets(seed0+b,proposed)
        rng = random.Random(seed0+b+700000000)
        accepted = []
        for t,a,keep in map(json.loads,(root/f'{seed0+b}.proposals').open()):
            assert next(stream)==(tuple(t),a)
            loops = sum(t[2*j:2*j+2].count(j) for j in range(5))
            assert keep == (rng.random()<3**(-(loops%2+a.bit_count()%2)))
            if keep:
                accepted.append([t,a])
        assert accepted==[r['gold'] for r in rows[size*b:size*(b+1)]]
        assert accepted[:64]==json.loads((root/f'{seed0+b}.panel').read_text())['gold']
for r in rows:
    t,a = r['gold']
    assert tuple(t) not in seen and valid[target_index[tuple(t)],a-1]
    seen.add(tuple(t))


def run(block):
    records = []
    for i in range(size):
        pos = size*block+i
        key = (seed0+block)*1000+i
        r,log = rows[pos],logs[pos]
        assert key==r['key']==log['key']
        rng = random.Random(key)
        assert r['noise']==[int(rng.random()<.05) for _ in range(42 if seed0 in (21801,21901) else 41 if seed0 in (21501,21601,21701) else 40 if seed0 in (21201,21301,21401,22101,22201) else 56)]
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
        if seed0==22201:
            records.append(rec)
            continue
        if seed0==22101:
            n = int((loss==loss.min()).sum())
            assert n==log["ties"]
            if n==4:
                assert pool[:4,1:].tolist()==log["tables"]
            rec["ties"] = n
            records.append(rec)
            continue
        if seed0==21901 and (loss==loss.min()).sum()!=4:
            assert log["ties"]==int((loss==loss.min()).sum())
            rec["ties"] = log["ties"]
            records.append(rec)
            continue
        if seed0 in (21501,21601,21701,21801,21901):
            if seed0 in (21701,21801,21901):
                from check_r217 import verify
            else:
                from check_r215 import verify
            verify(r,log,pool,votes,rec)
            records.append(rec)
            continue
        if seed0 in (21201,21301,21401):
            from check_r212 import verify
            verify(r,log,pool,rec,root)
            records.append(rec)
            continue
        asked = set(qs)
        for n in (48,56):
            x = log[str(n)]
            assert len(x['trace'])==8
            for j,(word,y) in enumerate(x['trace'],n-8):
                top = loss.argsort(kind='stable')[:16]
                v = votes[top]
                weights = np.ones(16, np.int64)
                if seed0 == 19401 and root.name == 'weighted':
                    gaps = loss[top]-loss[top[0]]
                    weights = np.array([19**(12-int(g)) if g<=12 else 0 for g in gaps])
                balance = np.minimum(weights@v, weights@(1-v))
                score = np.where(v[0]!=v[1], balance, -1)
                if seed0 == 19501 and root.name == "novelty":
                    options = np.flatnonzero(score == score.max())
                    assert word == min(options, key=lambda q: (q in asked, q))
                else:
                    assert word == np.argmax(score)
                asked.add(word)
                assert y==m.accepts(*r['gold'],m.WORDS[word])^r['noise'][j]
                loss += votes[:,word]!=y
                if seed0==20601 and j==50:
                    short = log['51']
                    assert short['trace']==x['trace'][:3]
                    winner = int(loss.argmin())
                    table = pool[winner,1:].tolist()
                    assert winner==short['selected'] and table==short['model']
                    rec['51'] = int(m.equivalent((table[:10],table[10]),r['gold']))
                    assert rec['51']==int(table==target)
            k = int(loss.argmin())
            assert k==x['selected'] and pool[k,1:].tolist()==x['model']
            u = pool[k,1:].tolist()
            exact = m.equivalent((u[:10],u[10]),r['gold'])
            assert exact==(u==target)
            rec[str(n)] = int(exact)
            if seed0 in (20501,20601):
                tied = np.flatnonzero(loss==loss.min())[:16]
                assert pool[tied,1:].tolist()==x['tied']
                rec[f'exact{n}'] = [int(m.equivalent((v[:10],v[10]),r['gold'])) for v in x['tied']]
                assert sum(rec[f'exact{n}'])<=1
            if seed0==20801 and n==56:
                other, other_votes, other_loss = alternate
                for word,y in x['trace']:
                    other_loss += other_votes[:,word]!=y
                v = other[other_loss.argmin(),1:].tolist()
                rec['cross'] = int(m.equivalent((v[:10],v[10]),r['gold']))
                assert rec['cross']==int(v==target)
            if seed0==20701 and n==56:
                fresh = full_pool(dict(trace=r["trace"]+log["48"]["trace"]+x["trace"]))
                assert hashlib.sha256(fresh.tobytes()).hexdigest()==x["fresh_digest"]
                assert fresh[0,1:].tolist()==x["fresh"] and int(fresh[0,0])==x["best"]
                canonical = min(pool[loss==loss.min(),1:].tolist())
                assert canonical==x["canonical"] and int(pool[-1,0])==x["cutoff"]
                rec["canonical"] = int(m.equivalent((canonical[:10],canonical[10]),r["gold"]))
                v = x["fresh"]
                rec["refresh"] = int(m.equivalent((v[:10],v[10]),r["gold"]))
                rec["admitted"] = bool((fresh[:,1:]==target).all(1).any())
                rec["skip"] = bool(loss.min()<=x["cutoff"])
                rec["improved"] = bool(x["best"]<loss.min())
                assert x["best"]<=loss.min() and not (rec["skip"] and rec["improved"])
                rec["strict"] = rec["refresh"] if rec["improved"] else rec["56"]
            if n==48:
                if seed0 == 19301:
                    fresh = full_pool(dict(trace=r["trace"]+x["trace"]))
                    assert hashlib.sha256(fresh.tobytes()).hexdigest()==x["fresh_digest"]
                    assert fresh[0,1:].tolist()==x["fresh"]
                    rec["admitted"] = bool((fresh[:,1:]==target).all(1).any())
                    rec["refresh"] = int(m.equivalent((x["fresh"][:10],x["fresh"][10]),r["gold"]))
                    canonical = min(pool[loss==loss.min(),1:].tolist())
                    assert canonical==x["canonical"] and int(pool[-1,0])==x["cutoff"]
                    rec["canonical"] = int(canonical==target)
                    rec["skip"] = bool(loss.min()<x["cutoff"])
                    if rec["skip"]: assert canonical==x["fresh"]
                assert x['loss']==loss.tolist()
                ranked = sorted(map(int,loss))
                rec['gap'] = ranked[1]-ranked[0]
                rec['mass'] = sum(19**(12+ranked[0]-v) for v in ranked[1:] if v-ranked[0]<=12)
                if seed0 in (21001,21101):
                    fit = json.loads((root/'fit.json').read_text())
                    prior = fit['weights']
                    modes = ('order','learned','analytic') if seed0==21001 else (
                        'learned','conditional','fallback','rule')
                    for mode in modes:
                        arm = log[mode]
                        rank = list(range(len(pool)))
                        if mode=='order':
                            rank.sort(key=lambda i:(loss[i],*pool[i,1:]))
                        final = loss.copy()
                        assert len(arm['trace'])==8
                        for j,(word,y) in enumerate(arm['trace'],48):
                            top = sorted(rank,key=final.__getitem__)[:16]
                            v = votes[top]
                            w = np.ones(16,np.int64)
                            tied = final[top[0]]==final[top[1]]
                            if mode=='conditional':
                                w = np.array(fit['conditional'][int(tied)],np.int64)
                            if mode=='learned' or (mode=='fallback' and not tied):
                                w = np.array(prior,np.int64)
                            if mode=='analytic' or (mode=='rule' and not tied):
                                gaps = final[top]-final.min()
                                w = np.array([19**(12-int(g)) if g<=12 else 0 for g in gaps],np.int64)
                            score = np.minimum(w@v,w@(1-v))
                            assert word==np.where(v[0]!=v[1],score,-1).argmax()
                            assert y==m.accepts(*r['gold'],m.WORDS[word])^r['noise'][j]
                            final += votes[:,word]!=y
                        assert arm['selected']==final.argmin()
                        table = pool[final.argmin(),1:].tolist()
                        assert table==arm['model']
                        rec[mode] = int(m.equivalent((table[:10],table[10]),r['gold']))
                        assert rec[mode]==int(table==target)
                if seed0==20901:
                    fresh = full_pool(dict(trace=r['trace']+x['trace']))
                    assert hashlib.sha256(fresh.tobytes()).hexdigest()==log['fresh']['fresh_digest']
                    order = sorted(range(len(pool)),key=lambda i:(loss[i],*pool[i,1:]))
                    for mode in ('order','fresh'):
                        arm = log[mode]
                        if mode=='order':
                            candidate_loss = loss[order]
                            predictions = votes[order]
                        else:
                            ids = [target_index[tuple(v[1:11])] for v in fresh]
                            predictions = (fresh[:,11,None]>>end[:,ids].T)&1
                            candidate_loss = fresh[:,0].astype(int)
                        final = loss.copy()
                        assert len(arm['trace'])==8
                        for j,(word,y) in enumerate(arm['trace'],48):
                            v = predictions[candidate_loss.argsort(kind='stable')[:16]]
                            counts = v.sum(0).astype(int)
                            assert word==np.where(v[0]!=v[1],np.minimum(counts,16-counts),-1).argmax()
                            assert y==m.accepts(*r['gold'],m.WORDS[word])^r['noise'][j]
                            candidate_loss += predictions[:,word]!=y
                            final += votes[:,word]!=y
                        assert arm['source_winner']==candidate_loss.argmin()
                        assert arm['selected']==final.argmin()
                        table = pool[final.argmin(),1:].tolist()
                        assert table==arm['model']
                        rec[mode] = int(m.equivalent((table[:10],table[10]),r['gold']))
                        assert rec[mode]==int(table==target)
                if seed0==20801:
                    assert root.name in ('fresh','frozen')
                    fresh = full_pool(dict(trace=r['trace']+x['trace']))
                    ids = [target_index[tuple(v[1:11])] for v in fresh]
                    new_votes = (fresh[:,11,None]>>end[:,ids].T)&1
                    updated = fresh, new_votes, fresh[:,0].astype(int)
                    rec['admitted'] = bool((fresh[:,1:]==target).all(1).any())
                    if root.name=='fresh':
                        assert hashlib.sha256(fresh.tobytes()).hexdigest()==x['fresh_digest']
                        assert fresh[0,1:].tolist()==x['fresh']
                        alternate = pool, votes, loss
                        pool, votes, loss = updated
                    else:
                        alternate = updated
        records.append(rec)
    return records


with mp.get_context('fork').Pool(3) as workers:
    blocks = workers.map(run,range(3))
with (root/'scores.jsonl').open('x') as fh:
    for records in blocks:
        for rec in records:
            print(json.dumps(rec),file=fh)
