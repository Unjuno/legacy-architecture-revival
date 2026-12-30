"""Two-metric paired gate for the FIFO mask cache."""
from check_r824 import verify,analyze,np
from r825 import Path,sys,json,cases,fifo,arms


def check(root):
    rows,peaks,audits = verify(root,cases,12,arms,fifo)
    bounds = (.0125,.9875)
    result = analyze(rows,peaks,audits,arms,825,bounds)
    values = np.array([[r['fifo'],r['learned']] for r in peaks]).reshape(16,8,2).mean(1)
    ix = np.random.default_rng(825).integers(16,size=(10000,16))
    a,b = values[ix].mean(1).T
    lo,hi = np.quantile(a/b,bounds)
    result['peak_ratio'] = values[:,0].mean()/values[:,1].mean()
    result['peak_ci'] = [lo,hi]
    if lo>1:
        result['status'] = 'FAIL'
    elif hi>1 and result['status']=='PASS':
        result['status'] = 'UNCERTAIN'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
