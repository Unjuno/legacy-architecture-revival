"""Audit integrated switch points including an abrupt late overflow."""
from r874 import arms,integrate,Path,sys,json,panel,cases
from check_r873 import checked,replay,np,original,stop
from r869 import stream,session


def exact_stop(a,edits):
    return stop('scan' if a=='integrated' else a,edits)


def boundaries():
    p,_,first,data = panel(874000)
    for j in range(1,16):
        for n in (16,17):
            counts = [4]*15
            counts[j-1] = n
            banks = stream(874000,first,counts)
            k,answers = integrate(p,data,banks)
            assert k==(16 if n==16 else (0 if j==1 else j))
            assert answers==session('adj',p,data,banks)[1]


def audit(root):
    boundaries()
    samples = replay(root,874001,arms,cases,checked,exact_stop)
    samples['ordinary'] = np.mean([samples[c] for c in original],axis=0)
    out = {}
    ids = np.random.default_rng(874).integers(64,size=(10000,64))
    for c,v in samples.items():
        avg = np.mean(v,axis=0)
        boot = np.array(v)[ids].mean(1)
        rec = dict(mean_ns=avg.tolist(),ns=np.percentile(v,[0,50,100],axis=0).tolist())
        for i in (1,2):
            rec[arms[i]] = [1-avg[3]/avg[i],*np.percentile(1-boot[:,3]/boot[:,i],[1.25,98.75])]
        out[c] = rec
    scan,shift = out['ordinary']['scan'],out['ordinary']['shift']
    out['status'] = ('PASS' if scan[1]>=.05 and shift[1]>=-.1 else
                     'FAIL' if scan[2]<.05 or shift[2]<-.1 else 'UNCERTAIN')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
