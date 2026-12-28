"""Decode the packed matrix independently of the native reader."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from check_r422 import verify, verdict


def report(root):
    old = Path('results/r422')
    with gzip.open('results/r420/41911.bin.gz') as f:
        exact = np.frombuffer(f.read(),np.uint8).reshape(-1,2,158)[:,0]
    info = verify(old,16,exact)
    widths = [(n-1).bit_length() for n in info['counts']]
    with gzip.open(old/'dictionary16.gz') as f:
        src = f.read()
    idx = np.frombuffer(src,'<u2',357000,44).reshape(-1,10)
    offsets = np.frombuffer(src,'<u4',10,4).astype(int)
    sizes = {'S':len(src)}
    for a in 'PB':
        with gzip.open(root/(a+'.gz')) as f:
            buf = f.read()
        stride = sum(widths) if a=='P' else (sum(widths)+7)//8*8
        assert int.from_bytes(buf[:4],'little')==stride and list(buf[44:54])==widths
        tail = 54+(35700*stride+7)//8
        assert buf[tail:]==src[offsets[0]:]
        assert np.array_equal(np.frombuffer(buf,'<u4',10,4),offsets-offsets[0]+tail)
        bits = np.unpackbits(np.frombuffer(buf[54:tail],np.uint8),bitorder='little').reshape(-1,stride)
        pos = 0
        for j,w in enumerate(widths):
            assert np.array_equal(bits[:,pos:pos+w] @ (1<<np.arange(w)),idx[:,j])
            pos += w
        assert not bits[:,pos:].any()
        sizes[a] = len(buf)
    fits = json.loads((root/'meta.json').read_text())['fits']
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==252 and len(fits)==6
    results = []
    for seed in range(42101,42104):
        extra = {'S':0}
        for m in fits:
            if m['seed']==seed:
                assert sizes[m['arm']]==m['size'] and min(m['build'],m['write'])>0
                extra[m['arm']] = m['build']+m['write']
        for j,pct in enumerate((5,25,50,90)):
            session = {}
            for a in 'SPB':
                times = sorted((r,setup+ns) for s,r,k,arm,setup,ns in runs
                               if (s,k,arm)==(seed,j,a) and min(setup,ns)>0)
                assert [r for r,t in times]==list(range(7))
                session[a] = sorted(t for r,t in times)[3]
            results.append(dict(seed=seed,pct=pct,session=session,
                                from_resident_S={a:t+extra[a] for a,t in session.items()},
                                overhead=session['P']/session['S']-1))
    saving = 1-sizes['P']/sizes['S']
    return dict(widths=widths,sizes=sizes,saving=saving,results=results,
                status=verdict([saving>=.15 and r['overhead']<=.1 for r in results if r['pct']==50]))


if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = report(root)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
