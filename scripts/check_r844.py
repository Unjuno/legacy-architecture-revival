from check_r843 import Path,sys,json,np,check,arms


def audit(root):
    out = check(root,arms+('backward',),84401)
    out['secondary_direct_status'] = out.pop('status')
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    times = np.array([[r['prepare_ns']+r[a][2] for a in ('backward','assist')]
                      for r in rows]).reshape(5,512,2).mean(1)
    draws = times[np.random.default_rng(844).integers(5,size=(10000,5))].mean(1)
    lo,hi = np.percentile(1-draws[:,0]/draws[:,1],[2.5,97.5])
    out['saving'] = [1-times[:,0].mean()/times[:,1].mean(),lo,hi]
    out['status'] = 'PASS' if lo>=.20 else 'FAIL' if hi<.20 else 'UNCERTAIN'
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
