"""Pin WebNLG blobs and split before encoding. Keep source and features private."""
import json
import hashlib
import random
import re
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as now
import xml.etree.ElementTree as ET
import numpy as np
from r621 import ROOT,teacher


def records(cache,manifest='R637_sources.json'):
    m = json.loads((ROOT/'research'/manifest).read_text())
    cache.mkdir(exist_ok=True)
    rows = []
    for path,sha in m['files'].items():
        local = cache/sha
        if not local.exists():
            url = 'https://raw.githubusercontent.com/ThiagoCF05/webnlg/'+m['revision']+'/'+path
            subprocess.run(['curl','-fsSL','--retry','3',url,'-o',str(local)],check=True)
        raw = local.read_bytes()
        assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==sha
        for e in ET.fromstring(raw).iter('entry'):
            texts = [x.findtext('text') for x in e.findall('lex') if x.get('comment')=='good']
            text = next((v.strip() for v in texts if v and v.strip()),None)
            if not text:
                continue
            triples = [tuple(z.strip() for z in t.text.split(' | ')) for t in e.findall('modifiedtripleset/mtriple')]
            assert triples and all(len(t)==3 for t in triples)
            norm = re.sub(r'\W+','',text.casefold())
            rows.append(dict(id=sha+':'+e.get('eid'),text=text,norm=norm,triples=triples,
                             subject=triples[0][0],labels=sorted({t[1] for t in triples})))
    assert len({r['id'] for r in rows})==len(rows)
    return rows


def split(rows,subject_only=False):
    from scipy.cluster.hierarchy import DisjointSet
    subjects = list(dict.fromkeys(r['subject'] for r in rows))
    ds = DisjointSet(subjects)
    seen = {}
    for r in rows:
        s = r['subject']
        for k in [r['norm'],*r['triples']]:
            ds.merge(s,seen.setdefault(k,s))
    def groups(merged):
        result = {}
        for r in rows:
            s = r['subject']
            result.setdefault(ds[s] if merged else s,[]).append(r)
        return list(result.values())
    grouped = groups(True)
    largest = max(map(len,grouped))
    fallback = subject_only or largest>len(rows)*.2
    if fallback:
        grouped = groups(False)
    rng = random.Random(63700)
    rng.shuffle(grouped)
    train,test = [],[]
    for group_id,g in enumerate(grouped):
        for r in g:
            r['group'] = group_id
        (test if len(test)<.3*len(rows) else train).extend(g)
    held = {k for r in test for k in [r['norm'],*r['triples']]}
    clean = [r for r in train if held.isdisjoint([r['norm'],*r['triples']])]
    assert fallback or len(clean)==len(train)
    rng.shuffle(clean)
    rng.shuffle(test)
    return clean[:1600],test[:900],dict(total=len(rows),largest=largest,fallback=fallback,purged=len(train)-len(clean))


def collect(cache,model,root,subject_only=False):
    train,test,meta = split(records(cache),subject_only)
    print(len(train),len(test),len({r['group'] for r in test}),meta,flush=True)
    assert len(test)>=400 and len({r['group'] for r in test})>=30
    root.mkdir()
    meta.update(train=len(train),test=len(test),commit=subprocess.getoutput('git rev-parse HEAD'))
    start = now()
    encode = teacher(model,embeddings=True)
    meta['load_ns'] = now()-start
    (root/'meta.json').write_text(json.dumps(meta)+'\n')
    with (root/'batches.jsonl').open('x') as out:
        for name,rows in [('train',train),('test',test)]:
            for i in range(0,len(rows),32):
                batch = rows[i:i+32]
                start = now()
                x = encode(batch)
                ns = now()-start
                with (cache/f'{name}{i}.npy').open('xb') as f:
                    np.save(f,x)
                print(json.dumps(dict(split=name,i=i,ids=[r['id'] for r in batch],ns=ns)),file=out,flush=True)


if __name__=='__main__':
    collect(*map(Path,sys.argv[1:4]),subject_only=sys.argv[4:]==["--subject-only"])
