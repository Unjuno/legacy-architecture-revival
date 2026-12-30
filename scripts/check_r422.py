"""Independently expand all chunk references and charge dictionary selection."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from check_r421 import verdict


def verify(root,w,exact):
    with gzip.open(root/f'dictionary{w}.gz') as src:
        buf = src.read()
    n = (158+w-1)//w
    header = np.frombuffer(buf,'<u4',n+1)
    assert header[0]==w
    idx = np.frombuffer(buf,'<u2',35700*n,4*(n+1)).reshape(-1,n)
    ends = list(map(int,header[1:]))+[len(buf)]
    assert ends[0]==4*(n+1)+idx.nbytes
    counts = []
    for j,(start,end) in enumerate(zip(ends,ends[1:])):
        entries = np.frombuffer(buf[start:end],np.uint8).reshape(-1,w)
        counts.append(len(entries))
        assert len(set(map(bytes,entries)))==len(entries)==len(np.unique(idx[:,j]))
        decoded = entries[idx[:,j]]
        target = exact[:,j*w:(j+1)*w]
        assert np.array_equal(decoded[:,:target.shape[1]],target)
        assert not decoded[:,target.shape[1]:].any()
    return dict(size=len(buf),counts=counts,index_bytes=idx.nbytes)


def report(root):
    with gzip.open('results/r420/41911.bin.gz') as src:
        exact = np.frombuffer(src.read(),np.uint8).reshape(-1,2,158)[:,0]
    info = {w:verify(root,w,exact) for w in (8,16,32,158)}
    selected = min(info,key=lambda w:(info[w]['size'],w))
    share = info[selected]['size']/exact.nbytes
    fits = json.loads((root/'meta.json').read_text())['fits']
    train = json.loads(Path('results/r419/meta.json').read_text())['fits']
    with (root/'runs.jsonl').open() as src:
        runs = list(map(json.loads,src))
    assert len(runs)==336 and len(fits)==3
    results = []
    for i,m in enumerate(fits):
        seed = 42101+i
        assert m['seed']==seed and m['fit']==41911+i
        h = next(t for t in train if t['n']==80 and t['seed']==m['fit'])
        ds = m['dictionaries']
        assert all(ds[str(w)]['size']==info[w]['size'] for w in info)
        creation = dict(E=m['compute']+m['write'],
                        W=m['compute']+ds['158']['build']+ds['158']['write'],
                        S=m['compute']+sum(t['build']+t['write'] for t in ds.values()),
                        T=m['convert']+m['pack']+sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns')))
        for j,pct in enumerate((5,25,50,90)):
            session,full = {},{}
            for a in 'EWST':
                times = sorted((r,setup+ns) for s,r,k,arm,setup,ns in runs
                               if (s,k,arm)==(seed,j,a) and min(setup,ns)>0)
                assert [r for r,t in times]==list(range(7))
                session[a] = sorted(t for r,t in times)[3]
                full[a] = session[a]+creation[a]
            results.append(dict(seed=seed,pct=pct,session=session,full=full,
                                saving=1-session['S']/session['T']))
    primary = [r for r in results if r['pct']==50]
    return dict(dictionaries=info,selected=selected,share=share,
                status=verdict([share<=.5 and r['saving']>=.2 for r in primary]),results=results)


if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = report(root)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
