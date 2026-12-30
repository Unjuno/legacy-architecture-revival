"""Validate each answer, trial order and amortization checkpoint."""
from r867 import permutations,Path,sys,json,inputs,compile_bank,evaluate
from check_r866 import np,gzip,reference


def audit(root):
    path = root/'runs.jsonl'
    samples = []
    with (path.open() if path.exists() else gzip.open(root/'runs.jsonl.gz','rt')) as file:
        for s in range(867001,867065):
            for f in range(2):
                r = json.loads(next(file))
                jobs = list(inputs(s,f))
                q = jobs[0][3]
                assert (s,f,list(map(list,q)))==(r['seed'],r['f'],r['q'])
                truth = [reference(ks,x,q) for ks,z,x,_ in jobs]
                assert sorted(map(tuple,r['trials']))==sorted(permutations('012'))
                for trial in r['trials']:
                    for times,out in trial.values():
                        assert out==truth and len(times)==5 and all(a<b for a,b in zip(times,times[1:]))
                samples.append(np.median([[t[a][0] for a in '012'] for t in r['trials']],axis=0))
        assert not file.read()
    x = np.array(samples)
    avg = x.mean(0)
    boot = x.reshape(64,2,3,5).mean(1)[np.random.default_rng(867).integers(64,size=(10000,64))].mean(1)
    lo,hi = np.percentile(boot[:,0,:]/boot[:,2,:],[2.5,97.5],axis=0)
    return dict(mean_ns=avg.tolist(),ns=np.percentile(x,[0,50,100],axis=0).tolist(),
                ratio=np.array([avg[0]/avg[2],lo,hi])[:,1:].tolist(),
                status='PASS' if lo[-1]>=2 else 'FAIL' if hi[-1]<2 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
