"""Check bit features, table entries, raw timings and break-even."""
from pathlib import Path
import json
from statistics import median
from r697 import bit_scores,compile_scores,likelihood,features,save


def audit(root):
    ratios,cross,meds = [],[],[]
    for s in range(69601,69606):
        raw = json.loads(Path(f'results/r696/{s}.json').read_text())
        runs = json.loads((root/f'{s}.json').read_text())
        for k,r in runs.items():
            w = likelihood(*raw['fits'][k]['estimates'])
            table = bytes.fromhex(r['table'])
            assert table==compile_scores(w)
            for target,obs,priority,arms in raw['data'][k]:
                vals = bit_scores(obs,table)
                assert vals==[table[81*(a+c)+9*(a+b)+a] for a,b,c,d in features(obs)]
                assert 255 not in vals
                assert sorted(priority,key=lambda i:-vals[i])[:4]==arms['fitted'][0]
            assert len(r['times'])==500
            a,b = [median(median(p[i]) for p in r['times']) for i in (0,1)]
            assert [a,b]==r['med'] and a/b==r['ratio']
            ratios.append(a/b)
            cross.append(int(r['setup']//(a-b))+1 if a>b else None)
            meds.append([a,b,r['setup']])
    assert ratios==json.loads((root/'report.json').read_text())['ratios']
    return dict(first_cheaper=cross,median_ns=list(map(median,zip(*meds))))


if __name__=='__main__':
    for name in ('r697','r698'):
        root = Path('results')/name
        report = audit(root)
        save(root/'audit.json',report)
        print(name,report)
