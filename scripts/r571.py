"""Factor world masks by first difference and benchmark independent processes."""
from functools import cache
from itertools import combinations
from pathlib import Path
from time import perf_counter_ns as now
import json,math,os,random,subprocess,sys
import numpy as np
from scipy.stats import t
from r567 import setup,synth,execute
from r569 import train,draw

arms = ['original','dense','factor']


class Row:
    def __init__(self,x,first):
        self.x,self.first = x,first

    def __getitem__(self,y):
        return sum(bits for i,bits in self.first[self.x^y] if self.x>>i&1)


def compact(dense=False):
    pairs = [(i,j) for i,j in combinations(range(8),2) if i//2!=j//2]

    @cache
    def build(s):
        if not s:
            return 1,[0]*24
        offset = 0
        masks = [0]*24
        for x in range(8):
            if not s>>x&1 or (x%2 and s>>(x-1)&1):
                continue
            n,child = build(s^(1<<x))
            for q,(i,j) in enumerate(pairs):
                if s>>i&1 and s>>j&1:
                    value = (1<<n)-1 if x==i else 0 if x==j else child[q]
                    masks[q] |= value<<offset
            offset += n
        return offset,masks

    n,masks = build(255)
    build.cache_clear()
    full = (1<<n)-1
    before = [[0]*8 for _ in range(8)]
    for (i,j),m in zip(pairs,masks):
        before[i][j],before[j][i] = m,full^m
    for i in range(0,8,2):
        before[i][i+1] = full
    first = []
    for diff in range(256):
        bins = []
        for i in range(8):
            if diff>>i&1:
                b = full
                for j in range(8):
                    if i!=j and diff>>j&1:
                        b &= before[i][j]
                if b:
                    bins.append((i,b))
        first.append(bins)
    wins = [Row(x,first) for x in range(256)]
    if dense:
        wins = [[row[v] for v in range(256)] for row in wins]
    return None,pairs,masks,full,wins,[0]+[i*math.log2(i) for i in range(1,n+1)]


def peak():
    return int(next(line.split()[1] for line in Path('/proc/self/status').read_text().splitlines()
                    if line.startswith('VmHWM:')))


def worker(mode,data):
    before = peak()
    start = now()
    ctx = setup() if mode=='original' else compact(mode=='dense')
    choose = train([],ctx,'combined')[1]
    init = now()-start
    rows = []
    for seed,j,g in data:
        ks = random.Random(f'{seed}/{j}').sample(range(2520),90)
        start = now()
        tree,_ = synth(g,ctx,mode,{},choose=choose)
        mid = now()
        answers = [execute(tree,k,ctx) for k in ks]
        end = now()
        rows.append(dict(tree=tree,answers=answers,build=mid-start,run=end-mid))
    return dict(before=before,peak=peak(),setup=init,rows=rows)


def summary(blocks):
    stats = {}
    for m in arms:
        runs = [b[m] for b in blocks]
        stats[m] = {}
        for k in ('before','peak','setup','build','run','total'):
            if k=='total':
                vals = [r['build']+r['run']+b['setup']/10000 for b in runs for r in b['rows']]
            elif k in ('build','run'):
                vals = [r[k] for b in runs for r in b['rows']]
            else:
                vals = [b[k] for b in runs]
            stats[m][k] = [min(vals),float(np.median(vals)),max(vals),float(np.mean(vals))]
    d = np.array([.9*b['dense']['peak']-b['factor']['peak'] for b in blocks])
    rad = t.ppf(.975,7)*d.std(ddof=1)/np.sqrt(8)
    return dict(stats=stats,interval_KiB=[d.mean()-rad,d.mean(),d.mean()+rad],
                status='PASS' if d.mean()-rad>=0 else 'FAIL' if d.mean()+rad<0 else 'UNCERTAIN')


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    data = list(draw(571))[128:]
    blocks = []
    for i in range(8):
        block = {}
        for m in random.Random(57100+i).sample(arms,3):
            out = subprocess.check_output([sys.executable,__file__,'worker',m],
                input=json.dumps(data[64*i:64*i+64]),text=True)
            block[m] = json.loads(out)
        blocks.append(block)
        (root/f'block{i}.json').write_text(json.dumps(block)+'\n')
    result = summary(blocks)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    if sys.argv[1]=='worker':
        print(json.dumps(worker(sys.argv[2],json.load(sys.stdin))))
    else:
        run(Path(sys.argv[1]))
