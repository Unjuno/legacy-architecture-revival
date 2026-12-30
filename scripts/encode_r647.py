"""Acquire support embeddings privately. Pass only strings to the frozen encoder."""
from pathlib import Path
import sys
import json
from time import perf_counter_ns as now
import numpy as np
from r621 import teacher,ROOT
from r645 import support,data,read


def run(cache,model,root):
    extra = support(cache,data(cache)[1])
    assert [r['id'] for r in extra]==read(ROOT/'results/r645/report.json')['report']['ids']
    root.mkdir()
    start = now()
    encode = teacher(model,embeddings=True)
    load = now()-start
    with (root/'times.jsonl').open('x') as f:
        for i in range(0,len(extra),32):
            batch = [dict(text=r['text']) for r in extra[i:i+32]]
            start = now()
            x = encode(batch)
            elapsed = now()-start
            with (cache/f'r647_{i}.npy').open('xb') as out:
                np.save(out,x)
            print(json.dumps(dict(i=i,count=len(x),ns=elapsed,load_ns=load if not i else 0)),file=f,flush=True)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
