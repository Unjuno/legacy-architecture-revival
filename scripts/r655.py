"""Separate slot ranking, size and external permissions on fixed scores."""
from pathlib import Path
import json
import sys
import numpy as np
from r621 import ROOT
from r651 import compare
from r654 import masks


def study():
    d = json.loads((ROOT/'results/r654/runs.json').read_text())
    ref = json.loads((ROOT/'results/r642/report.json').read_text())['report']['sparse']['learned']['ids']
    r = d['runs']['additive']
    logits,bonus = np.array(r['logits']),np.array(r['bonus'])
    old = np.argsort(-logits[:,:5],kind='stable')
    full = np.argsort(-logits,kind='stable')
    original = np.tile(np.arange(5),(len(old),1))
    actual = np.array([len(row) for row in d['gold']])
    base = np.array([len(row) for row in ref])
    novel = np.array([max(row)>=190 for row in d['gold']])

    def optimum(order):
        prefix = np.take_along_axis(logits,order[:,:3],axis=1).cumsum(axis=1)+bonus
        return prefix.argmax(axis=1)+1

    old_n,full_n = optimum(old),optimum(full)
    summary,flags = {},{}
    for mode,order in [('raw',original),('old',old),('full',full)]:
        for size,n in [('base',base),('old',old_n),('full',full_n),('true',actual)]:
            key = mode+'_'+size
            decisions = [set(v[:k]) for v,k in zip(order,n,strict=True)]
            if key=='full_full':
                assert all(v==set(np.flatnonzero(masks[j])) for v,j in zip(decisions,r['choices'],strict=True))
            if key=='old_old':
                # Independent enumeration over every old-only legal subset.
                legal = masks[masks[:,5:].sum(axis=1)==0]
                score = logits@legal.T+bonus[:,legal.sum(axis=1)-1]
                assert all(v==set(np.flatnonzero(legal[j])) for v,j in zip(decisions,score.argmax(axis=1),strict=True))
            correct = np.array([{b[j] for j in sel}==set(g) for b,sel,g in
                                zip(d['bank'],decisions,d['gold'],strict=True)],int)
            flags[key] = correct
            summary[key] = [int(correct.sum()),int(correct[novel].sum())]
    contrasts = {}
    for key in ('old_old','raw_base'):
        delta = flags['full_full']-flags[key]
        stats = compare([delta],d['groups'])
        if key=='raw_base':
            stats['status'] = 'descriptive'
        for subset,chosen in [('known',delta[~novel]),('novel',delta[novel])]:
            stats[subset] = [int((chosen==1).sum()),int((chosen==-1).sum())]
        contrasts[key] = stats
    return dict(summary=summary,contrasts=contrasts,hits={k:v.tolist() for k,v in flags.items()})


if __name__=='__main__':
    out = Path(sys.argv[1])
    report = study()
    if out.exists():
        assert json.loads(out.read_text())==report
    else:
        with out.open('x') as f:
            print(json.dumps(report),file=f)
    print(report['summary'],report['contrasts'])
