"""Independently replay every decision and check exact trace digests."""
from hashlib import sha256
from pathlib import Path
from statistics import median
import struct
import sys
from r690 import ROOT,read,save,workload


def replay(s,tasks):
    seed = s-800
    data = (ROOT/f'r689/{seed}.dag').read_bytes()
    assert sha256(data).hexdigest()==read(ROOT/f'r686/20-19-{seed}.json')['dag']['sha256']
    pool = struct.unpack_from('<128I',data)
    digest = sha256()
    occupied = set()
    counts = {}
    for j,(mask,flip) in enumerate(tasks,1):
        slots = [i for i in range(20) if mask>>i&1]
        i = (len(data)-512)//7-1
        trace = []
        address = 1
        while i<1<<23:
            pos = 512+i*7
            x = pool[data[pos]]
            trace.append(x)
            assert len(trace)<=19
            bit = (sum(x>>k&1 for k in slots)>=3)^(len(trace)==flip)
            if address<65536:
                occupied.add(address)
            address = address*2+bit
            off = pos+1+3*bit
            i = int.from_bytes(data[off:off+3],'little')
        assert i==mask|(1<<23) and flip<=len(trace)
        digest.update(struct.pack('<20I',len(trace),*trace,*([0]*(19-len(trace)))))
        if j in (100,1000,10000):
            counts[str(j)] = len(occupied)
    return digest.hexdigest(),counts


def audit(root):
    results = []
    for s in range(69001,69004):
        tasks = workload(s)
        assert len({m for m,_ in tasks})==10000
        digest,fill = replay(s,tasks)
        arms = {}
        for arm in ('0','10','14','16','lazy','dag'):
            raw = read(root/f'{s}-{arm}.json')
            assert digest==raw['digest']
            assert [(p,f) for p,f,t in raw['rows']]==tasks
            if arm=='lazy':
                assert raw['fill']==fill
            if arm!='dag':
                assert raw['size']<=384*1024
            times = [t for p,f,t in raw['rows']]
            assert min(times)>0
            setup = raw['offline']+raw['setup']
            totals = [setup+sum(times[:n]) for n in (100,1000,10000)]
            arms[arm] = dict(total_ns=totals,setup_ns=setup,peak=raw['peak'],
                             timing_ns=[min(times),median(times),max(times)])
        total = {a:v['total_ns'][-1] for a,v in arms.items()}
        best = min(('0','10','14','16'),key=total.get)
        results.append(dict(seed=s,arms=arms,best=best,fill=fill,ratio=total['lazy']/total['14']))
    def status(flags):
        return 'PASS' if all(flags) else 'FAIL' if not any(flags) else 'UNCERTAIN'
    return dict(results=results,primary=status([r['best']=='14' for r in results]),
                lazy=status([r['ratio']<=.9 for r in results]))


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    save(root/'report.json',report)
    print(report['primary'], report['lazy'])
    for r in report['results']:
        print(r['seed'],r['fill'],r['ratio'])
        for arm,v in r['arms'].items():
            print(arm,[round(t/1e9,3) for t in v['total_ns']],v['peak'])
