"""Dispatch on intermediate graph sizes from archived endpoint measurements."""
from statistics import median
from r811 import stream as paired
from r813 import Path,sys,json,frozen,measure,tasks,sizes,np,replay,execute as fixed_run

fixed = ('selected','cold_f','filtered')
arms = (*fixed,'frozen','pooled','scaled')
vertices = (48,80)
base = Path(__file__).resolve().parents[1]/'results'


def stream():
    return paired(first=81401,vertices=vertices)


def anchors():
    old = json.loads((base/'r813/summary.json').read_text())['mean_us']
    ratio = old['filtered']/old['full']
    rows = list(map(json.loads,(base/'r811/runs.jsonl').read_text().splitlines()))
    costs = {}
    for key in tasks:
        for v in (32,96):
            group = [r for r in rows if tuple(r['key'][1:4])==key and r['key'][-1]==v]
            assert len(group)==32
            raw = np.array([[[median(r[str(k)][m]) for m in ('selected','cold_f','cold_r')]
                             for k in sizes] for r in group])
            costs[(*key,v)] = raw.mean(0)*[1,1,ratio]
    return costs


def decode(cost):
    assert cost.shape==(4,3) and np.isfinite(cost).all()
    return [fixed[i] for i in cost.argmin(1)]


def fit():
    costs = anchors()
    old = frozen()
    table = {}
    for key in tasks:
        a,b = costs[(*key,32)],costs[(*key,96)]
        table[(*key,0)] = ['filtered' if m=='cold_r' else m for m in old[key][0]]
        table[(*key,1)] = decode((a+b)/2)
        for v in vertices:
            table[(*key,v)] = decode(((96-v)*a+(v-32)*b)/64)
    assert all(len(row)==4 and set(row)<=set(fixed) for row in table.values())
    return table


def choose(m,g,o,q,table):
    d = round(sum(map(len,g.values()))/len(g))
    b = sum(len(g[u])>16 for u in o.values())
    slot = 0 if m=='frozen' else 1 if m=='pooled' else len(g)
    return table[d,len(o),b,slot][sizes.index(len(q))]


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    return fixed_run(m,g,o,q,table)


if __name__=='__main__':
    measure(Path(sys.argv[1]),fit,stream,execute,arms,814)
