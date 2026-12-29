"""Check transcripts by direct lexicographic truth and independent closure."""
from pathlib import Path
import sys,json
from r575 import load,datasets,arms,build,ask_one,report


def verify(g,r,answer):
    n = len(r)
    winner,log = answer
    order = sorted(range(n),key=r.__getitem__)
    assert winner==max(g,key=lambda x:tuple(x>>i&1 for i in order))
    pred = [0 if i%2==0 else 1<<(i-1) for i in range(n)]
    for code in log:
        i,j = divmod(code//2,n)
        assert 0<=i<n and i//2!=j//2 and code%2==(r[i]<r[j])
        a,b = (i,j) if code%2 else (j,i)
        pred[b] |= 1<<a
    for k in range(n):
        for i in range(n):
            if pred[i]>>k&1:
                pred[i] |= pred[k]
    for x in g:
        for i in range(n):
            if (x&~winner)>>i&1:
                assert (x^winner)&pred[i]


def audit(root,number=575,methods=arms,make=build,draw=datasets,summarize=report):
    blocks = load(root)
    count = 0
    for b,(c,seed,data) in zip(blocks,draw(number),strict=True):
        assert (b['c'],b['seed'])==(c,seed)
        for m in methods:
            if number in (578,579,580):
                # Repeated arms share a process, unlike the R575 fork workers.
                assert b[m]['peak']>0 and b[m]['before']>0
                if b[m]['peak']<b[m]['before']:
                    print('INVALID shared VmHWM',seed,m,b[m]['before'],b[m]['peak'])
            else:
                assert b[m]['peak']>=b[m]['before']
            for job,(g,ranks) in zip(b[m]['jobs'],data,strict=True):
                assert len({tuple(r) for r in ranks})==90
                fn = make(m,g,c)
                prefixes = set()
                for k,(answer,r) in enumerate(zip(job['answers'],ranks,strict=True),1):
                    assert sorted(r)==list(range(2*c)) and all(r[i]<r[i+1] for i in range(0,2*c,2))
                    assert list(ask_one(fn,r))==answer
                    verify(g,r,answer)
                    count += 1
                    if hasattr(fn,'size'):
                        prefixes.update(tuple(answer[1][:i]) for i in range(len(answer[1])+1))
                        if k in (1,10,90):
                            assert len(prefixes)==fn.size()==job['sizes'][(1,10,90).index(k)]
        if number==575:
            for v,l in zip(b['vote']['jobs'],b['lazy']['jobs']):
                assert v['answers']==l['answers']
    assert summarize(blocks,methods)==json.loads((root/'report.json').read_text())
    print(count,'verified')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
