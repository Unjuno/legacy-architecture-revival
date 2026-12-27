"""Post hoc minority vote mass along each realized trajectory."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
splits = {a:[] for a in 'RLDH'}
with (root/'tasks.jsonl').open() as f:
    for row in map(json.loads,f):
        pool = np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(1024,12)
        for a,records in splits.items():
            loss = pool[:,0].astype(int)
            values = []
            for q,y in row[a]['trace'][36:]:
                state = np.zeros(len(pool),np.uint8)
                for c in bin(q+1)[3:]:
                    state = pool[np.arange(len(pool)),1+2*state+int(c)]
                votes = (pool[:,11]>>state)&1
                gap = loss-loss.min()
                weights = 19*(gap==0)+(gap==1)
                yes = weights@votes
                total = weights.sum()
                values.append(min(yes,total-yes)/total)
                loss += votes!=y
            assert bytes(pool[loss.argmin(),1:]).hex()==row[a]['model']
            records.append(values)
print(json.dumps({a:dict(mean=np.mean(x),first=np.mean(np.array(x)[:,0]),
                         unanimous=int((np.array(x)==0).sum())) for a,x in splits.items()},indent=2))
