"""Matched supervision for a small neural extractor, with and without compilation."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now

import numpy as np
from scipy.stats import t
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neural_network import MLPClassifier
from r621 import data,frame,gen
from check_r621 import follows
from experiments.r61_faustus_transfer.h2_dev import path_answer

arms = ['direct','compiled','table']


def run(root,source):
    root.mkdir()
    table = json.loads((source/'frames.json').read_text())
    support,cases = data()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),cpu=list(os.sched_getaffinity(0)),
                source=source.name,training=[])
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(62301,62313):
            rng = random.Random(seed)
            start = now()
            vectorizer = TfidfVectorizer(analyzer='char',ngram_range=(3,3))
            x = vectorizer.fit_transform(list(table))
            model = MLPClassifier(hidden_layer_sizes=(16,),solver='lbfgs',max_iter=500,random_state=seed)
            model.fit(x,list(table.values()))
            ready = now()
            cache = dict(zip(table,model.predict(x).tolist(),strict=True))
            meta['training'].append([seed,ready-start,now()-ready,x.shape[1],model.n_iter_])
            def classify(keys,arm):
                if arm=='table':
                    return [table.get(k,-1) for k in keys]
                if arm=='compiled':
                    misses = [k for k in keys if k not in cache]
                    if not misses:
                        return [cache[k] for k in keys]
                    predictions = iter(model.predict(vectorizer.transform(misses)).tolist())
                    return [cache[k] if k in cache else next(predictions) for k in keys]
                return model.predict(vectorizer.transform(keys)).tolist()
            def predict(story,arm):
                labs = classify([frame.key(f) for f in story['facts']],arm)
                pred = {f['fact_id']:gen.REL[y] for f,y in zip(story['facts'],labs) if y>=0}
                return labs,[path_answer(story,q,pred) for q in story['queries']]
            for arm in arms:
                classify([frame.key(v) for v,_ in support[:6]],arm)
            for s,sid,mode,story,_ in cases:
                if s!=seed-200:
                    continue
                record = dict(seed=seed,sid=sid,mode=mode)
                for _ in range(3):
                    for arm in rng.sample(arms,3):
                        start = now()
                        labels,answers = predict(story,arm)
                        elapsed = now()-start
                        row = record.setdefault(arm,[labels,answers,[]])
                        assert row[:2]==[labels,answers]
                        row[2].append(elapsed)
                assert record['direct'][:2]==record['compiled'][:2]
                print(json.dumps(record),file=f)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


def audit(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    cases = {(sid,m):story for s,sid,m,story,g in data()[1]}
    assert len(rows)==len(cases)==len({(r['sid'],r['mode']) for r in rows})==480
    report = {}
    for mode in ['known','novel']:
        stats = report[mode] = {}
        subset = [r for r in rows if r['mode']==mode]
        times = {}
        for arm in arms:
            scores = []
            for r in subset:
                story = cases[r['sid'],mode]
                labels,answers,v = r[arm]
                assert r['direct'][:2]==r['compiled'][:2]
                assert min(v)>0 and len(v)==3
                assert answers==[follows(story,labels,q) for q in story['queries']]
                scores.append((int(answers[0])+int(not answers[1]))/2)
            raw = np.array([r[arm][2] for r in subset])
            times[arm] = np.median(raw,axis=1).reshape(12,20).mean(1)
            stats[arm] = dict(answer=np.mean(scores),mean_ns=times[arm].mean(),
                              range_ns=np.quantile(raw,[0,.5,1]).tolist())
        if mode=='known':
            delta = 1-times['table']/times['direct']
            radius = t.ppf(.975,11)*delta.std(ddof=1)/np.sqrt(12)
            lo,hi = delta.mean()-radius,delta.mean()+radius
            stats['saving'] = [lo,delta.mean(),hi]
            stats['status'] = ('FAIL' if hi<.5 or stats['table']['answer']<1 else
                               'PASS' if lo>=.5 else 'UNCERTAIN')
    print(json.dumps(report))
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    root,source = map(Path,sys.argv[1:3])
    if sys.argv[3:]!=['check']:
        run(root,source)
    audit(root)
