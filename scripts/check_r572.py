"""Verify every recorded transcript and its logical sufficiency."""
import json,sys
from pathlib import Path
from r572 import orders,summary,draw,compact,train,direct,compiled,query

def audit(root,number=572,extra=None,custom=None,summarize=None):
    extra = extra or {}
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    ctx = compact()
    choose = train([],ctx,'combined')[1]
    for row,(seed,j,g) in zip(rows,list(draw(number))[128:],strict=True):
        assert (row['seed'],row['j'],row['group'])==(seed,j,g)
        methods = {'direct':direct(g),'compiled':compiled(g,ctx,choose)}
        if custom:
            methods = custom(g,ctx,choose)
        methods.update({m:fn(g) for m,fn in extra.items()})
        assert set(methods)==set(row)-{"seed","j","group"}
        ranks = list(orders(seed,j))
        assert len(set(map(tuple,ranks)))==90
        for k,r in enumerate(ranks):
            assert sorted(r)==list(range(8)) and all(r[i]<r[i+1] for i in range(0,8,2))
            gold = max(g,key=lambda x:sum(((x>>i)&1)<<(7-r[i]) for i in range(8)))
            for m,decide in methods.items():
                answer = row[m]['answers'][k]
                assert answer==query(decide,r) and answer[0]==gold
                pred = [0,1,0,4,0,16,0,64]
                for code in answer[1]:
                    i,h = divmod(code//2,8)
                    assert i//2!=h//2 and code%2==(r[i]<r[h])
                    a,b = (i,h) if code%2 else (h,i)
                    pred[b] |= 1<<a
                for h in range(8):
                    for i in range(8):
                        if pred[i]>>h&1:
                            pred[i] |= pred[h]
                for x in g:
                    for i in range(8):
                        if (x&~gold)>>i&1:
                            assert (x^gold)&pred[i]
    meta = json.loads((root/'meta.json').read_text())
    result = summarize(rows,meta) if summarize else summary(rows,meta,['compiled','direct',*extra])
    assert result==json.loads((root/'report.json').read_text())
    print(len(rows)*90*len(methods),'transcripts verified')


if __name__=='__main__':
    audit(Path(sys.argv[1]))
