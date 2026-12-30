"""Verify complete prefixes against archived decision graph digests and time traces."""
from hashlib import sha256
from pathlib import Path
from statistics import median
import struct
import sys
from r689 import ROOT,read,save


def verify(root,seed):
    data = (root/f'{seed}.dag').read_bytes()
    digest = read(ROOT/'r686'/f'20-19-{seed}.json')['dag']['sha256']
    assert sha256(data).hexdigest()==digest
    pool = struct.unpack_from('<128I',data)
    entry = (len(data)-512)//7-1
    def edge(i,bit):
        off = 513+i*7+bit*3
        return int.from_bytes(data[off:off+3],'little')
    ref = read(root/f'{seed}-dag.json')['rows']
    assert len(set(r[0] for r in ref))==len(ref)==256
    for j,(mask,_,trace) in enumerate(ref):
        i = entry
        for k,x in enumerate(trace,1):
            assert x==pool[data[512+7*i]]
            i = edge(i,((x&mask).bit_count()>=3) != (k==(0,1,5,10)[j%4]))
        assert i==mask|(1<<23)
    out = {}
    for arm in ['0','10','14','16','dag']:
        r = read(root/f'{seed}-{arm}.json')
        if arm!='dag':
            prefix = (root/f'{seed}-{arm}.prefix').read_bytes()
            assert len(prefix)==1<<int(arm)
            assert r['size']==512+15504*20+len(prefix)
            def check(j,i):
                if j<len(prefix) and i<1<<23:
                    assert prefix[j]==data[512+i*7]
                    check(2*j,edge(i,0))
                    check(2*j+1,edge(i,1))
            check(1,entry)
        assert all(m==p and trace==expected for (m,t,trace),(p,_,expected)
                   in zip(r['rows'],ref,strict=True))
        times = [row[1] for row in r['rows']]
        setup = sum(r['costs'])+r['load']
        out[arm] = dict(size=r['size'],peak=r['peak'],setup=setup,
                        ns=[min(times),median(times),max(times)],
                        projected=[median(times)+setup/n for n in (100,10000)])
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    runs = [verify(root,s) for s in range(68201,68204)]
    ratios = [r['0']['ns'][1]/r['16']['ns'][1] for r in runs]
    status = ('FAIL' if max(ratios)<2 or max(r['16']['size'] for r in runs)>384*1024
              else 'PASS' if min(ratios)>=2 else 'UNCERTAIN')
    save(root/'report.json',dict(runs=runs,ratios=ratios,status=status))
    print(status,ratios)
    for k in runs[0]:
        print(k, runs[0][k]['size'],max(r[k]['peak'] for r in runs),
              [round(median(v)) for v in zip(*[[r[k]['setup'],r[k]['ns'][1],*r[k]['projected']] for r in runs])])
