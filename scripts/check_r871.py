"""Verify switch revision and compare monitoring overhead."""
from check_r870 import replay,np,json,Path,sys
from r871 import arms


def audit(root):
    samples = replay(root,871001,arms,True)
    ids = np.random.default_rng(871).integers(64,size=(10000,64))
    out = {}
    for m,v in samples.items():
        x = np.array(v)
        avg = x.mean(0)
        boot = x[ids].mean(1)
        out[m] = dict(mean_ns=avg[:3].tolist(),bank_uses=avg[3],
                      ns=np.percentile(x[:,:3],[0,50,100],axis=0).tolist(),
                      saving=[1-avg[1]/avg[2],*np.percentile(1-boot[:,1]/boot[:,2],[1.25,98.75])])
    rise,mix = [out[m]['saving'] for m in ('rise','mix')]
    out['status'] = ('PASS' if rise[1]>=.1 and mix[1]>=-.1 else
                     'FAIL' if rise[2]<.1 or mix[2]<-.1 else 'UNCERTAIN')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
