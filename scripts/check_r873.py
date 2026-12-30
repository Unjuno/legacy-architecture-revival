"""Audit nominal and excluded-position panels."""
from r873 import Path,sys,json,arms,cases,original,build
from check_r872 import np,replay,stop as standard


def stop(a,edits):
    if a in ('adj','spaced'):
        return standard(a,edits)
    for j,changed in enumerate(edits):
        locations = {(i*175//16+j)%175 for i in range(16)}
        if (len(changed)>16 if a=='scan' else len(changed & locations)>2):
            return j+1 if j else 0
    return 16


def checked(s,first,case):
    banks = build(s,first,case)
    if case.startswith('blind'):
        for q in banks:
            assert all(q[i*175//16]==first[i*175//16] for i in range(16))
    return banks


def audit(root):
    samples = replay(root,873001,arms,cases,checked,stop)
    samples['ordinary'] = np.mean([samples[c] for c in original],axis=0)
    out = {}
    ids = np.random.default_rng(873).integers(64,size=(10000,64))
    for c,v in samples.items():
        avg = np.mean(v,axis=0)
        boot = np.array(v)[ids].mean(1)
        out[c] = dict(mean_ns=avg.tolist(),ns=np.percentile(v,[0,50,100],axis=0).tolist(),
                      saving=[1-avg[2]/avg[1],*np.percentile(1-boot[:,2]/boot[:,1],[1.25,98.75])])
    stress,other = out['blind64']['saving'],out['ordinary']['saving']
    out['status'] = ('PASS' if stress[1]>=.2 and other[1]>=-.1 else
                     'FAIL' if stress[2]<.2 or other[2]<-.1 else 'UNCERTAIN')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
