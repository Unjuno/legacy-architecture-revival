"""Verify routing under reversed origin order, then replay all answers."""
from check_r809 import analyze,replay,validate
from r810 import Path,sys,json,fit,stream,choose,execute,arms,tasks,sizes


if __name__=='__main__':
    root = Path(sys.argv[1])
    table = fit()
    validate(table,tasks)
    checked = 0
    for (_,d,n,b,t),g,o,q in stream():
        assert len(set(o.values()))==n
        assert sum(len(g[u])>16 for u in o.values())==b
        rev = dict(reversed(list(o.items())))
        for m in arms[3:]:
            for k in sizes:
                same = choose(m,g,o,q[:k],table)==choose(m,g,rev,q[:k],table)
                assert same==(m!='single')
                checked += 1
    records = replay(root,fit,stream,execute,choose,arms)
    result = analyze(records,arms,tasks,810)
    result['order_checks'] = checked
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
