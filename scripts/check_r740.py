"""Independent eight-bit replay of decision masks and exact grid masses."""
from r740 import GRID, TRUTH, FIRST, np, Path, sys, json, save, SCALE
from r729 import RATES


def probabilities():
    # Rows are eight observed bits, columns eight noiseless bits.
    code = np.arange(256,dtype=np.uint16)
    count = np.array([int(i).bit_count() for i in code])
    tp = count[code[:,None]&code]
    fn,fp = count[None,:]-tp,count[:,None]-tp
    tn = 8-tp-fn-fp
    def mass(grid,den):
        return sum((den-m)**tp*m**fn*a**fp*(den-a)**tn for m,a in grid)
    return mass([(round(20*m),round(20*a)) for m,a in RATES],20),mass(GRID,100)


def check(root):
    train,test = probabilities()
    values,positions = [],[]
    for fit in range(73701,73706):
        rows = json.loads((root/f'{fit}.json').read_text())
        assert len(rows)==40
        for row in rows:
            for arm in row:
                base,fixed,ctrl = np.array(arm['bags'])
                change = np.argwhere(base!=fixed)
                assert change.tolist()==arm['changes']
                assert np.all(ctrl[base==fixed]==base[base==fixed])
                for i,j in change:
                    assert any(np.array_equal(TRUTH[base[i,j]],TRUTH[k]) for k in fixed[i,:j])
                assert all(len(set(map(tuple,TRUTH[r])))==4 for r in fixed)
                positions.append([len(change),len(set(change[:,0]))])
                for bags,ref in zip((base,fixed,ctrl),arm['totals'],strict=True):
                    signatures = (np.array([128,64,32,16])@TRUTH[FIRST]+
                                  np.array([8,4,2,1])@TRUTH[bags])
                    ids = np.repeat(signatures,16,axis=0)
                    ix = np.arange(256)[:,None],ids
                    scores = train[ix]
                    mask = scores==scores.max(1,keepdims=True)
                    num = (test[ix]*mask).sum(1)
                    assert sum(int(v)*(SCALE//int(n)) for v,n in zip(num,mask.sum(1)))==ref
                    values.append(ref/(15*len(GRID)*100**8*SCALE))
    a = np.array(values).reshape(5,40,2,3)
    d = a[:,:,:,1]-a[:,:,:,0]
    rng = np.random.default_rng(74099)
    draws = [d[np.arange(5)[:,None],rng.integers(40,size=(100,5,40))].mean((1,2))
             for _ in range(100)]
    lo,hi = np.quantile(np.concatenate(draws),[.0125,.9875],axis=0)
    status = ['UNCERTAIN' if x==y else 'PASS' if x>=.0025 else
              'FAIL' if y<.0025 else 'UNCERTAIN' for x,y in zip(lo,hi)]
    report = dict(mean=a.mean((0,1)).tolist(),interval=[lo.tolist(),hi.tolist()],status=status,
                  changes=np.array(positions).reshape(-1,2,2).sum(0).tolist())
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
