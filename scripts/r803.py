"""Compare interpolation with additional latency anchors to a revised rule."""
from r802 import (Path,sys,json,median,mean,cases,measure,fixed,fit as endpoints,
                  execute as run,sizes)

arms = (*fixed,'hand','endpoints','learned')
degrees = (14,18)


def fit():
    base = endpoints()
    data = Path(__file__).resolve().parents[1]/'results/r802/runs.jsonl'
    rows = list(map(json.loads,data.read_text().splitlines()))
    assert len(rows)==384
    costs = {(d,n,k,m):mean(median(r[str(k)][m]) for r in rows if r['key'][2:]==[d,n])
             for d in (12,16,20) for n in (2,8) for k in sizes for m in fixed}
    table = {}
    for (d,n,k),old in base.items():
        if 12<=d<=20:
            a = min(16,d//4*4)
            best = min(fixed,key=lambda m:(a+4-d)*costs[a,n,k,m]+(d-a)*costs[a+4,n,k,m])
            table[d,n,k] = [old,best]
        elif d in (8,24):
            table[d,n,k] = [old,old]
    return table


def choose(m,g,o,q,table):
    d = round(sum(map(len,g.values()))/len(g))
    n,k = len(o),len(q)
    if m=='hand':
        if (n==2 and d<18) or (n==8 and d<=12):
            return 'selected'
        return 'cold_f' if k==24 and n==2 else 'cold_r'
    return table[d,n,k][int(m=='learned')]


def execute(m,g,o,q,table):
    if m not in fixed:
        m = choose(m,g,o,q,table)
    return run(m,g,o,q,table)


def stream():
    return cases(range(80301,80317),degrees)


if __name__=='__main__':
    measure(Path(sys.argv[1]),fit,stream,execute,arms,803)
