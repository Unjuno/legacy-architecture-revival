"""Replay discrete masks, optimize independently and decompose missed sets."""
import json
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
from r651 import compare
from r621 import ROOT


def audit(path):
    d = json.loads(path.read_text())
    masks = [c for n in range(1,4) for c in combinations(range(8),n)]
    base = json.loads((ROOT/'results/r642/report.json').read_text())['report']['sparse']['learned']['ids']
    bank = d['bank']
    gold = [set(g) for g in d['gold']]
    assert len(gold)==len(bank)==len(base)==768
    assert all(len(set(row))==8 and all(0<=k<190 for k in row[:5]) and
               all(190<=k<2932 for k in row[5:]) for row in bank)
    for i,row in enumerate(bank):
        assert set(row[:len(base[i])])==set(base[i])
    oracle = np.array([g<=set(b) for g,b in zip(gold,bank)],int)
    novel = np.array([max(g)>=190 for g in gold])
    report = dict(possible=int(oracle.sum()),novel_possible=int(oracle[novel].sum()))
    hits = {}
    for name,r in d['runs'].items():
        choices = r['choices']
        assert len(choices)==768 and all(type(i)==int and 0<=i<92 for i in choices)
        if name=='additive':
            for j,logits,bonus in zip(choices,r['logits'],r['bonus'],strict=True):
                scores = [sum(logits[k] for k in m)+bonus[len(m)-1] for m in masks]
                assert abs(max(scores)-scores[j])<1e-9
        predictions = [{row[k] for k in masks[j]} for j,row in zip(choices,bank)]
        hits[name] = np.array([g==p for g,p in zip(gold,predictions)],int)
        assert (hits[name]<=oracle).all()
        before = np.array([set(b)==g for b,g in zip(base,gold)],int)
        delta = hits[name]-before
        def fresh(v):
            return {k for k in v if k>=190}
        report[name] = dict(exact=int(hits[name].sum()),gains=int((delta==1).sum()),losses=int((delta==-1).sum()),
                           novel_exact=int(hits[name][novel].sum()),novel_emitted=sum(len(fresh(p)) for p in predictions),
                           novel_correct=sum(len(fresh(p)&g) for p,g in zip(predictions,gold)),
                           size=sum(len(p)==len(g) for p,g in zip(predictions,gold)),
                           micro_f1=2*sum(len(p&g) for p,g in zip(predictions,gold))/(sum(map(len,predictions))+sum(map(len,gold))))
    assert before.sum()==267
    diff = [hits[str(j)]-hits['additive'] for j in range(65401,65406)]
    report['primary'] = compare(diff,d['groups'])
    lo,hi = report['primary']['interval']
    report['primary']['status'] = 'UNCERTAIN' if lo==hi else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root/'runs.json')
    out = root/'report.json'
    if out.exists():
        assert json.loads(out.read_text())==report
    else:
        with out.open('x') as f:
            print(json.dumps(report,indent=2),file=f)
    print(report)
