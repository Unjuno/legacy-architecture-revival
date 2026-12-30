"""Oracle feasibility. Store no source text or identifiers imported from the OWL."""
from pathlib import Path
import json
import sys
from r649 import inventory,schema
from check_r649 import read


def evaluate(source,cache):
    prior,search,edit,selector = map(read,[642,649,650,651])
    known,novel,_ = inventory(source,cache)
    all_ids = sorted(schema(source))
    index = {v:i for i,v in enumerate(novel)}
    banks = {k:[] for k in ['selector','1','5','20','100','any']}
    combined = selector['combined']
    for i,row in enumerate(search['rows']):
        old = edit['prior'][i]
        original = prior['gold'][i]
        required = {k for k in original if k<190}
        extra = set(row['reachable'])
        candidates = {index[all_ids[k]] for k in combined['unions'][i]}
        pools = dict(selector=candidates,any=extra)
        for k in [1,5,20,100]:
            pools[str(k)] = {v for j,v in enumerate(row['reachable'])
                             if min(row[name]['ranks'][j] for name in ('word','char','dense'))<=k}
        for name,pool in pools.items():
            # Other external IDs cannot help exact recovery. Intersection suffices.
            available = bool(extra) and row['missing']==0 and extra<=pool
            fixed = available and len(extra)==1 and required==set(old[:2])
            single = available and len(extra)==1 and required<=set(old) and len(set(old)-required)<=1
            flexible = available and required<=set(old)
            flags = list(map(int,[fixed,single,flexible,available]))
            assert flags==sorted(flags)
            banks[name].append(flags)
            if name=='selector':
                target = required|{190+j for j in extra}
                outcomes = [set(old[:2]+[190+j]) for j in candidates]
                choices = [set(old+[190+j]) for j in candidates if len(old)<3]
                choices.extend((set(old)-{v})|{190+j} for j in candidates for v in old)
                assert fixed==(not row['missing'] and target in outcomes)
                assert single==(not row['missing'] and target in choices)
    summary = {name:list(map(sum,zip(*rows))) for name,rows in banks.items()}
    assert summary['selector'][0]+267==combined['upper']
    assert summary['any'][1]+267==sum(edit['possible'])
    assert summary['any'][3]+690==search['summary']['ceiling']
    for a,b in zip(['1','5','20','100'],['5','20','100','any']):
        assert all(x<=y for x,y in zip(summary[a],summary[b]))
    return dict(summary=summary,decision='PASS' if summary['selector'][1]>=8 else 'FAIL',banks=banks)


if __name__=='__main__':
    source,cache,path = map(Path,sys.argv[1:])
    report = evaluate(source,cache)
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        with path.open('x') as f:
            print(json.dumps(report),file=f)
    print(report['decision'],report['summary'])
