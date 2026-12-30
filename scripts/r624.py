"""R624 coverage intervention. Replay the archived teacher without model files."""
import json
import random
import subprocess
import sys
from pathlib import Path
from time import perf_counter_ns as clock

import numpy as np
from scipy.stats import t
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neural_network import MLPClassifier
from r621 import ROOT, frame, gen, novel, teacher
from check_r621 import follows
from experiments.r61_faustus_transfer.h2_dev import path_answer

phrases = [
    ['H is one of T’s parents.', 'T grew up as the child of H.',
     'H brought T into the world.', 'T calls H their parent.'],
    ['H forms a segment of T.', 'T contains H as a constituent.',
     'H makes up a fraction of T.', 'T has H as one of its parts.'],
    ['H stands within the boundaries of T.', 'T is home to the site of H.',
     'H occupies a spot in T.', 'T is where H is situated.'],
    ['H draws a paycheck from T.', 'T has H on its payroll.',
     'H holds a job with T.', 'T is the company that hired H.']]
forms = {r:[p.replace('H','{head}').replace('T','{tail}') for p in ps]
         for r,ps in zip(gen.REL,phrases,strict=True)}
gold = {p:i for i,r in enumerate(gen.REL) for p in forms[r]}
keys = sorted(gold)
base = json.loads((ROOT/'results/r621/frames.json').read_text())
assert len(keys)==16 and not set(keys).intersection(base)
assert not set(keys).intersection(p for ps in novel.values() for p in ps)


def stories(seed):
    rng = random.Random(seed)
    names = gen.Names(rng,set())
    for j in range(12):
        s = gen.story(rng,names,forms,f'{seed}-{j}',range(4))
        pos,neg = s['queries']
        neg['target'] = pos['target']
        neg['relations'] = pos['relations'].copy()
        i = rng.randrange(len(pos['relations']))
        neg['relations'][i] = rng.choice([r for r in gen.REL if r!=pos['relations'][i]])
        for q in s['queries']:
            del q['answer']
        for f in s['facts']:
            assert gold[frame.key(f)]==gen.REL.index(f.pop('relation'))
            del f['template_id']
        yield s


def controls(table,seed):
    vec = TfidfVectorizer(analyzer='char',ngram_range=(3,3))
    x = vec.fit_transform(list(table))
    net = MLPClassifier(hidden_layer_sizes=(16,),solver='lbfgs',max_iter=500,random_state=seed)
    net.fit(x,list(table.values()))
    cache = dict(zip(table,net.predict(x).tolist(),strict=True))

    def mlp(facts):
        ks = [frame.key(f) for f in facts]
        missing = [k for k in ks if k not in cache]
        extra = dict(zip(missing,net.predict(vec.transform(missing)).tolist())) if missing else {}
        return [cache[k] if k in cache else extra[k] for k in ks]
    return dict(exact=frame.bind(table),nearest=frame.bind(table,True),mlp=mlp)


def score(s,fn):
    start = clock()
    labels = fn(s['facts'])
    pred = {f['fact_id']:gen.REL[y] for f,y in zip(s['facts'],labels,strict=True) if y>=0}
    answers = [path_answer(s,q,pred) for q in s['queries']]
    ns = clock()-start
    assert answers==[follows(s,labels,q) for q in s['queries']]
    return dict(labels=labels,answers=answers,ns=ns)


def collect(root,model):
    root.mkdir()
    start = clock()
    predict = teacher(model)
    ready = clock()
    probes = [dict(head='Alice',tail='Bob',text=k.format(head='Alice',tail='Bob')) for k in keys]
    votes = frame.compile_bank(probes,predict(probes))
    meta = dict(load_ns=ready-start,probe_ns=clock()-ready,votes=votes,
                commit=subprocess.getoutput('git rev-parse HEAD'),setup={})
    (root/'probes.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'rows.jsonl').open('x') as out:
        for seed in range(62401,62413):
            order = [random.Random(seed+i*100).sample(forms[r],4) for i,r in enumerate(gen.REL)]
            arms = {'teacher':predict}
            for n in (0,2,3,4):
                start = clock()
                subset = [k for group in order for k in group[:n]]
                table = base | {k:votes[k] for k in subset}
                mid = clock()
                arms.update({f'{n}_{k}':v for k,v in controls(table,seed).items()})
                meta['setup'][f'{seed}_{n}'] = [subset,mid-start,clock()-mid]
                arms[f'{n}_author'] = frame.bind(base | {k:gold[k] for k in subset})
            for s in stories(seed):
                row = {k:score(s,v) for k,v in arms.items()}
                print(json.dumps(dict(seed=seed,id=s['story_id'],row=row)),file=out,flush=True)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    collect(Path(sys.argv[1]),Path(sys.argv[2]))
