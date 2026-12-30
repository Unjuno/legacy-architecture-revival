"""Offline frame registration, kept separate from the unseen R621 condition."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now

from r621 import data,frame,gen,novel,teacher
from check_r621 import follows

forms = sorted(x for phrases in novel.values() for x in phrases)
seeds = range(62201,62213)


def facts(names):
    batch = []
    for text in forms:
        h,t = ('Alice','Bob') if names is None else (names.make(),names.make())
        batch.append(dict(head=h,tail=t,text=text.format(head=h,tail=t)))
    return batch


def batches():
    # Use only an entity exclusion set. Never fit on R621 story text or labels.
    support,cases = data()
    used = {f[k] for f,_ in support for k in ('head','tail')}
    used.update(f[k] for _,_,_,story,_ in cases for f in story['facts'] for k in ('head','tail'))
    yield 0,[facts(None)]
    for seed in seeds:
        names = gen.Names(random.Random(seed),used)
        yield seed,[facts(names) for _ in range(4)]


def run(root,model):
    root.mkdir()
    start = now()
    predict = teacher(model)
    meta = dict(load_ns=now()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                cpu=list(os.sched_getaffinity(0)),python=sys.version,forms=forms)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'votes.jsonl').open('x') as f:
        for seed,groups in batches():
            rows = []
            for batch in groups:
                start = now()
                labels = predict(batch)
                mid = now()
                bank = frame.compile_bank(batch,labels)
                rows.append(dict(labels=labels,teacher_ns=mid-start,compile_ns=now()-mid))
                assert [bank[x] for x in forms]==labels
            print(json.dumps(dict(seed=seed,rounds=rows)),file=f,flush=True)


def audit(root):
    from experiments.r61_faustus_transfer.h2_dev import path_answer
    rows = list(map(json.loads,(root/'votes.jsonl').read_text().splitlines()))
    samples = [(sid,story) for _,sid,mode,story,_ in data()[1] if mode=='novel']
    assert len(samples)==240
    gold = {x:gen.REL.index(r) for r in novel for x in novel[r]}
    results = []
    for (seed,groups),row in zip(batches(),rows,strict=True):
        assert seed==row['seed'] and len(groups)==len(row['rounds'])
        labels = [v['labels'] for v in row['rounds']]
        assert all(len(y)==8 and set(y)<=set(range(4)) for y in labels)
        if seed==0:
            banks = dict(named=frame.compile_bank(groups[0],labels[0]),author=gold,none={})
        else:
            banks = dict(one=frame.compile_bank(groups[0],labels[0]),
                         four=frame.compile_bank(sum(groups,[]),sum(labels,[])),
                         rotated=frame.compile_bank(groups[0],labels[0][1:]+labels[0][:1]))
            for x,votes in zip(forms,zip(*labels),strict=True):
                assert banks['four'][x]==min(range(4),key=lambda i:(-votes.count(i),i))
        for arm,bank in banks.items():
            classify = frame.bind(bank)
            answers = []
            for sid,story in samples:
                y = classify(story['facts'])
                predicted = {f['fact_id']:gen.REL[v] for f,v in zip(story['facts'],y) if v>=0}
                output = [path_answer(story,q,predicted) for q in story['queries']]
                assert output==[follows(story,y,q) for q in story['queries']]
                answers.append(output)
            results.append(dict(seed=seed,arm=arm,labels=[bank.get(x,-1) for x in forms],
                                correct=sum(bank.get(x)==gold[x] for x in forms),
                                accuracy=sum(int(a)+int(not b) for a,b in answers)/480,answers=answers))
    report = {}
    for arm in ('none','rotated','one','four','named','author'):
        subset = [r for r in results if r['arm']==arm]
        scores = [r['accuracy'] for r in subset]
        report[arm] = dict(banks=len(subset),perfect=sum(r['correct']==8 for r in subset),
                           mean=sum(scores)/len(scores),low=min(scores),high=max(scores),
                           by_form=[sum(r['labels'][i]==gold[x] for r in subset) for i,x in enumerate(forms)])
        if arm in ('one','named'):
            report[arm]['status'] = 'PASS' if report[arm]['perfect']==len(subset) and min(scores)==1 else 'FAIL'
        print(arm,report[arm])
    for name,obj in [('report',report),('predictions',dict(ids=[s for s,_ in samples],results=results))]:
        path = root/(name+'.json')
        if path.exists():
            assert json.loads(path.read_text())==obj
        else:
            path.write_text(json.dumps(obj)+'\n')


if __name__=='__main__':
    root,model = map(Path,sys.argv[1:3])
    if sys.argv[3:]!=['check']:
        run(root,model)
    audit(root)
