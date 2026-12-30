"""Isolate an origin feature on independently sampled skewed graphs."""
from collections import defaultdict
from r804 import Path,sys,workloads,measure,fixed,choose as frozen
from r802 import execute as run,median,mean,json,sizes
from check_r804 import replay,summarize,np

arms = (*fixed,'hand','pooled','split','single')


def fit():
    data = Path(__file__).resolve().parents[1]/'results/r804/runs.jsonl'
    cells = defaultdict(list)
    for row in map(json.loads,data.read_text().splitlines()):
        _,d,n,h,_ = row['key']
        for k in sizes:
            for tag in (-1,h):
                cells[d,n,k,tag].append([median(row[str(k)][m]) for m in fixed])
    assert len(cells)==48
    table = {}
    for key,rows in cells.items():
        assert len(rows)==(64 if key[-1]==-1 else 32)
        table[key] = fixed[min(range(3),key=lambda i:mean(r[i] for r in rows))]
    return table


def choose(m,g,o,q,table):
    if m=='hand':
        return frozen(m,g,o,q,table)
    if m=='single':
        return 'cold_r' if len(g[next(iter(o.values()))])>16 else 'selected'
    tag = int(len(g[next(iter(o.values()))])>16) if m=='split' else -1
    return table[round(sum(map(len,g.values()))/len(g)),len(o),len(q),tag]


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    return run(m,g,o,q,table)


def stream():
    return workloads(80501)


def check(root):
    records = replay(root,fit,stream,execute,choose,arms)
    result = summarize(records,arms,805,1.05)
    a = np.array([r[1][4:6] for r in records]).reshape(16,64,2).mean(1)
    ix = np.random.default_rng(805).integers(16,size=(10000,16))
    pooled,split = a[ix].mean(1).T
    result['split_over_pooled'] = dict(ratio=a[:,1].mean()/a[:,0].mean(),
        ci=np.quantile(split/pooled,[.025,.975]).tolist(),
        changed=sum(r[2][1]!=r[2][2] for r in records))
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        check(root)
    else:
        measure(root,fit,stream,execute,arms,805)
