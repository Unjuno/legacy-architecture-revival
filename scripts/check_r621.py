"""Recompute R621 bank labels and answer paths without the runtime executor."""
from collections import Counter,defaultdict
from pathlib import Path
import json
import sys
import numpy as np
from scipy.stats import t
from r621 import data,arms,gen,frame,bank,novel


def follows(story,labels,q):
    edges = defaultdict(list)
    for f,y in zip(story['facts'],labels,strict=True):
        assert type(y) is int and -1<=y<4
        if y>=0:
            edges[f['head']].append((gen.REL[y],f['tail']))
    def visit(u,i):
        if i==len(q['relations']):
            return u==q['target']
        return any(visit(v,i+1) for rel,v in edges[u] if rel==q['relations'][i])
    return visit(q['start'],0)


def audit(root):
    support,cases = data()
    votes = defaultdict(Counter)
    info = json.loads((root/'support.json').read_text())
    for (f,_),y in zip(support,info['labels'],strict=True):
        votes[frame.key(f)][y] += 1
    assert len(votes)==8 and all(sum(c.values())==16 for c in votes.values())
    table = json.loads((root/'frames.json').read_text())
    assert table=={k:sorted(c,key=lambda x:(-c[x],x))[0] for k,c in votes.items()}
    assert not set(table).intersection(x for forms in novel.values() for x in forms)
    assert set(table)==set(x for forms in bank.values() for x in forms)
    report = {}
    for mode in ('known','novel'):
        stats = report[mode] = {}
        means = {}
        for arm in arms:
            rec = json.loads((root/(arm+'.json')).read_text())
            by_seed = defaultdict(list)
            hits,nfacts = 0,0
            for (s,sid,m,story,gold),r in zip(cases,rec['rows'],strict=True):
                assert (s,sid,m)==(r['seed'],r['sid'],r['mode'])
                if m!=mode:
                    continue
                assert 0<r['encode_ns']<=r['total_ns']
                assert [follows(story,gold,q) for q in story['queries']]==[True,False]
                assert r['answers']==[follows(story,r['labels'],q) for q in story['queries']]
                if arm=='table':
                    assert r['labels']==[table.get(frame.key(f),-1) for f in story['facts']]
                correct = (int(r['answers'][0])+int(not r['answers'][1]))/2
                by_seed[s].append([correct,r['encode_ns'],r['total_ns'],int(r['answers'][0]),int(not r['answers'][1])])
                hits += sum(x==y for x,y in zip(gold,r['labels'],strict=True))
                nfacts += len(gold)
            raw = np.array([by_seed[s] for s in range(62101,62113)])
            assert raw.shape==(12,20,5)
            means[arm] = raw.mean(1)
            avg = means[arm].mean(0)
            stats[arm] = dict(answer=avg[0],fact=hits/nfacts,positive=avg[3],negative=avg[4],
                              mean_ns=avg[2],encode_ns=avg[1],range_ns=np.quantile(raw[:,:,2],[0,.5,1]).tolist(),
                              peak_kib=rec['peak_kib'],payload=rec['bytes'],stories_s=1e9/avg[2])
            print(mode,arm,avg[0],hits/nfacts,avg[2]/1e6,rec['peak_kib'],rec['bytes'])
        loss = means['teacher'][:,0]-means['table'][:,0]
        savings = 1-means['table'][:,2]/means['teacher'][:,2]
        def ci(v):
            rad = t.ppf(.9875,11)*v.std(ddof=1)/np.sqrt(12)
            return [v.mean()-rad,v.mean(),v.mean()+rad]
        a,b = ci(loss),ci(savings)
        cost = all(stats['table'][k]<=stats['teacher'][k] for k in ('peak_kib','payload'))
        if stats['teacher']['answer']<.95 or a[0]==a[2]:
            status = 'UNCERTAIN'
        elif not cost or a[0]>.01 or b[2]<.50:
            status = 'FAIL'
        elif a[2]<=.01 and b[0]>=.50:
            status = 'PASS'
        else:
            status = 'UNCERTAIN'
        stats.update(status=status,loss=a,savings=b)
        print(status,a,b)
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
