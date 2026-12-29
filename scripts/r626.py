"""Compare review policies on a frozen grammar with a shared base prediction."""
from itertools import combinations
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock

from r621 import frame, gen, novel, teacher, bank
from r624 import base, keys as previous

phrases = [
    ['H is a biological parent of T.', 'T was born to parent H.',
     'H is raising their child T.', 'T is the son or daughter of H.'],
    ['H is an integral element of T.', 'T incorporates H among its components.',
     'H is a subdivision of T.', 'T counts H as a constituent part.'],
    ['H is physically situated within T.', 'T surrounds the site occupied by H.',
     'H lies on the grounds of T.', 'T contains the premises of H.'],
    ['H is a staff member at T.', 'T pays H a wage as an employee.',
     'H joined the workforce of T.', 'T is the employer of H.']]
forms = {r:[p.replace('H','{head}').replace('T','{tail}') for p in ps]
         for r,ps in zip(gen.REL,phrases,strict=True)}
gold = {p:i for i,r in enumerate(gen.REL) for p in forms[r]}
keys = sorted(gold)
assert len(keys)==16 and set(keys).isdisjoint(previous+list(base))
assert all(p not in gold for d in (novel,bank) for ps in d.values() for p in ps)
seeds = range(62601,62613)


def probes(seed):
    names = gen.Names(random.Random(seed+10000),set())
    facts = []
    for k in keys:
        h,t = (names.make(),names.make()) if seed else ('Alice','Bob')
        facts.append(dict(head=h,tail=t,text=k.format(head=h,tail=t)))
    return facts


def stories(seed, forms=forms, gold=gold, count=24):
    rng = random.Random(seed)
    names = gen.Names(rng,set())
    for j in range(count):
        s = gen.story(rng,names,forms,f'{seed}-{j}',range(len(forms[gen.REL[0]])))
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


def collect(root,model):
    root.mkdir()
    start = clock()
    predict = teacher(model)
    meta = dict(load_ns=clock()-start,commit=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta)+'\n')
    with (root/'probes.jsonl').open('x') as out:
        for seed in [0,*seeds]:
            start = clock()
            facts = probes(seed)
            y = predict(facts)
            mid = clock()
            table = frame.compile_bank(facts,y)
            print(json.dumps(dict(seed=seed,table=table,probe_ns=mid-start,
                                  compile_ns=clock()-mid)),file=out,flush=True)


if __name__=='__main__':
    collect(Path(sys.argv[1]),Path(sys.argv[2]))
