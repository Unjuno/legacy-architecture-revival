"""Enumerate response histories and verify the compiled choices."""
from itertools import combinations
from math import lcm
import json
from r729 import BAGS, FIRST, SHIFT, RATES, tasks, np, Path, sys, save
from r694 import PAIRS

ACTIVE = [set(combinations(b,2)) for b in BAGS]
TRUTH = np.array([[k in a for k in PAIRS] for a in ACTIVE])


def verify(nodes,masks,mode,grid=SHIFT):
    miss,alarm = np.rint(20*np.array(RATES)).astype(np.int64).T
    p = np.where(TRUTH[:,:,None],20-miss,alarm)
    mass = [np.ones((15,5),dtype=np.int64)]
    branches = []
    for d in range(8):
        used = nodes[2**d-1:2**(d+1)-1]
        branches.append(len(set(used)))
        values = []
        for i in range(2**d-1,2**(d+1)-1):
            a = mass[i]
            if d>=4 and mode:
                values.append(sum((a*factor).sum(2).max(1) for factor in (p,20-p)))
            mass.extend([a*(20-p[nodes[i]]),a*p[nodes[i]]])
        if d<4 or mode==0:
            assert used==[FIRST[d%4]]*len(used)
        elif isinstance(mode,tuple):
            start = 0
            for length in mode:
                if start+length>d:
                    break
                start += length
            width = 2**(d-start)
            for j in range(0,len(used),width):
                assert used[j:j+width]==[sum(values[j:j+width]).argmax()]*width
        elif mode==1:
            assert used==[np.sum(values,0).argmax()]*len(used)
        else:
            assert used==np.argmax(values,axis=1).tolist()
    for w,mask in zip(mass[255:],masks,strict=True):
        scores = w.sum(1)
        assert mask==sum(1<<i for i,v in enumerate(scores) if v==max(scores))
    # Common integer denominator for uniform key prior and tie breaking.
    scale = lcm(*range(1,16))
    expected = []
    for miss,alarm in grid:
        pos = np.where(TRUTH,100-round(100*miss),round(100*alarm))
        paths = [np.ones(15,dtype=np.int64)]
        for i,bag in enumerate(nodes):
            paths.extend([paths[i]*(100-pos[bag]),paths[i]*pos[bag]])
        assert np.all(np.sum(paths[255:],0)==100**8)
        total = sum(int(v)*(scale//mask.bit_count()) for mask,row in zip(masks,paths[255:])
                    for k,v in enumerate(row) if mask&(1<<k))
        expected.append(total/(15*scale*100**8))
    return branches,expected


def check(root):
    raw = json.loads((root/'policies.json').read_text())
    policies = raw['policies']
    details = [list(verify(*policy,i)) for i,policy in enumerate(policies)]
    hits = []
    for seed in range(72901,72906):
        data = json.loads((root/f'{seed}.json').read_text())
        for task,(key,valid,results) in zip(tasks(seed),data,strict=True):
            rates,target,order,draws,shapes,dest = task
            assert key==target
            pairs = {tuple(sorted((shapes[i],shapes[j]))) for i,j in combinations(range(32),2)
                     if dest[i]==dest[j]}
            assert valid==(PAIRS[key] in pairs)
            for (nodes,masks),(leaf,pick,exact) in zip(policies,results,strict=True):
                prefix = 0
                for depth,u in enumerate(draws):
                    y = PAIRS[key] in ACTIVE[nodes[2**depth-1+prefix]]
                    prefix = 2*prefix+int(y^(u<rates[int(not y)]))
                assert prefix==leaf and pick==next(k for k in order if masks[leaf]&(1<<k))
                assert exact==(pick==key or (not valid and PAIRS[pick] not in pairs))
                hits.append([int(key==pick),valid,valid*exact,exact])
    h = np.array(hits).reshape(25,100,15,3,4)
    flip = h[:,:,:,2,0]-h[:,:,:,1,0]
    d = flip.mean(2)
    rng = np.random.default_rng(72999)
    draws = [d[np.arange(25)[:,None],rng.integers(100,size=(100,25,100))].mean((1,2))
             for _ in range(100)]
    lo,hi = np.quantile(draws,[.025,.975])
    status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN')
    report = dict(hits=h.sum((0,1,2)).tolist(),delta=d.mean(),interval=[lo,hi],status=status,
                  flips=[int((flip==i).sum()) for i in (1,-1,0)],details=details,
                  expected=np.mean([x[1] for x in details],1).tolist(),build_ns=raw['ns'])
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
