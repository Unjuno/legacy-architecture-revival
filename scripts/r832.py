"""Guard the cost of long immutable adjacency concatenations."""
from r831 import Path,sys,json,measure,profile,builder,stress
from check_r831 import inspect_panel,describe,np
from experiments.faustus_minimal.column_queries import immutable_columns

arms = ('list','tuple','freeze','hybrid')
levels = (0,25,75)


def cases():
    return stress(83201,levels)


def check(root):
    t,y,l = inspect_panel(root,cases,arms,832,levels)
    for key,g,jobs in cases():
        for mode in arms[1:]:
            channels,_ = immutable_columns(g,mode)
            assert all(type(bucket) is tuple for group in channels
                       for column in group.values() for bucket in column)
    result = {level:describe(t[i::3],y[i::3],l[i::3],arms) for i,level in enumerate(levels)}
    result['all'] = describe(t,y,l,arms)
    ix = np.random.default_rng(832).integers(16,size=(10000,16))
    passed,failed = True,False
    for name,x,limit,controls in [('time',t[:,:,0],1.05,3),('peak',y[:,:,2],.80,1)]:
        a = x.reshape(16,6,4).mean(1)[ix].mean(1)
        ratio = a[:,3]/a[:,:controls].min(1)
        lo,hi = np.quantile(ratio,[.0125,.9875])
        result[name] = dict(ratio=x[:,3].mean()/x[:,:controls].mean(0).min(),ci=[lo,hi])
        passed &= hi<=limit
        failed |= lo>limit
    result['status'] = 'PASS' if passed else 'FAIL' if failed else 'UNCERTAIN'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        result = check(root)
        with (root/'summary.json').open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    else:
        measure(root,cases,arms,builder,832,(16,))
        profile(root,cases,arms,builder)
