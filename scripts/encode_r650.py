"""Encode the seen portion of the external schema for all-ID competition."""
import sys
from pathlib import Path
from time import perf_counter_ns as now
import json
import numpy as np
from r649 import inventory,schema,teacher


def collect(source,cache,model,out):
    known,_,_ = inventory(source,cache)
    props = schema(source)
    texts = [props[k] for k in sorted(set(known)&set(props))]
    assert len(texts)==123
    out.mkdir()
    start = now()
    encode = teacher(model,embeddings=True)
    load = now()-start
    with (out/'times.jsonl').open('x') as f:
        for i in range(0,len(texts),32):
            start = now()
            x = encode([dict(text=t) for t in texts[i:i+32]])
            ns = now()-start
            with (cache/f'r650_{i}.npy').open('xb') as h:
                np.save(h,x)
            print(json.dumps(dict(i=i,ns=ns,count=len(x),load=load if not i else 0)),file=f,flush=True)


if __name__=='__main__':
    collect(*map(Path,sys.argv[1:]))
