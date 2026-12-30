"""Replay R803 and account for the historical benchmark time used by each fit."""
from r803 import Path,sys,json,fit,stream,execute,choose,arms,degrees,fixed,sizes
from check_r802 import replay,summarize


def training_ns(name):
    data = Path(__file__).resolve().parents[1]/'results'/name/'runs.jsonl'
    return sum(sum(r[str(k)][m]) for r in map(json.loads,data.read_text().splitlines())
               for k in sizes for m in fixed)


if __name__=='__main__':
    root = Path(sys.argv[1])
    records = replay(root,fit,stream,execute,choose,arms)
    result = summarize(records,arms,degrees,803,.95)
    result['anchor_candidate_ns'] = {r:training_ns(r) for r in ('r801','r802')}
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
