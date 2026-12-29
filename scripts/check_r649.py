"""Reconstruct editing decisions and counts using numeric records only."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]/'results'


def read(i):
    return json.loads((root/f'r{i}/report.json').read_text())['report']


def verify():
    original,search,edits = map(read,[642,649,650])
    rows = search['rows']
    assert len(rows)==len(edits['prior'])==768
    assert sum(r['missing']==0 for r in rows)==search['summary']['ceiling']
    for name in ('word','char','dense'):
        for cutoff in (1,5,20,100):
            count = sum(rank<=cutoff for r in rows for rank in r[name]['ranks'])
            assert count==search['summary'][name][str(cutoff)]['hits']
        for r in rows:
            assert (r[name]['first'] in r['reachable'])==(1 in r[name]['ranks'])
    for name,selected in edits['selected'].items():
        gains = losses = correct = accepted = total = 0
        for i,(row,prior,gold,key) in enumerate(zip(rows,edits['prior'],original['gold'],selected,strict=True)):
            assert sorted(prior)==original['sparse']['learned']['ids'][i]
            assert len(row['reachable'])+row['missing']==sum(k>=190 for k in gold)
            truth = {k for k in gold if k<190}|{190+k for k in row['reachable']}
            before = not row['missing'] and set(prior)==truth
            prediction = prior
            if key!=-1:
                assert 0<=key<search['summary']['candidates']
                prediction = prior[:2]+[190+key]
                accepted += 1
                correct += key in row['reachable']
            after = not row['missing'] and set(prediction)==truth
            if after and not before:
                assert edits['possible'][i]
            gains += after and not before
            losses += before and not after
            total += after
        reported = edits['summary'][name]
        assert [accepted,correct,total,gains,losses]==[reported[k] for k in ('accepted','correct','exact','gains','losses')]
    print('Verified all archived ranks at four cutoffs and six edit policies')


if __name__=='__main__':
    verify()
