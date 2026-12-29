"""Extract schema independently of WebNLG evaluation labels."""
from pathlib import Path
from xml.etree import ElementTree as ET
import hashlib
import re
import sys
from time import perf_counter_ns as now
import json
import numpy as np
from r621 import teacher
from evaluate_r638 import data

digest = 'a0ca30c8f25cf2d2957639dcad4fd1115f37a856d6d542fd50bba3bf9fa6bf9f'
prefix = 'http://dbpedia.org/ontology/'


def schema(source):
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest
    result = {}
    for node in ET.fromstring(raw):
        if node.tag not in ['{http://www.w3.org/2002/07/owl#}'+k for k in ('ObjectProperty','DatatypeProperty')]:
            continue
        uri = node.attrib['{http://www.w3.org/1999/02/22-rdf-syntax-ns#}about']
        if not uri.startswith(prefix):
            continue
        name = uri[len(prefix):]
        fields = {}
        for child in node:
            if child.get('{http://www.w3.org/XML/1998/namespace}lang')=='en' and child.text:
                fields.setdefault(child.tag.split('}')[-1],child.text.strip())
        label = fields.get('label') or re.sub('([a-z])([A-Z])',r'\1 \2',name.replace('_',' '))
        result.setdefault(name,(label+' '+fields.get('comment','')).strip())
    return result


def inventory(source,cache):
    descriptors = schema(source)
    train = data(cache)[0]
    known = sorted({k for r in train for k in r['labels']})
    novel = sorted(set(descriptors)-set(known))
    return known,novel,[descriptors[k] for k in novel]


def encode(source,cache,model,out):
    known,novel,texts = inventory(source,cache)
    out.mkdir()
    start = now()
    predict = teacher(model,embeddings=True)
    load = now()-start
    with (out/'times.jsonl').open('x') as f:
        for i in range(0,len(texts),32):
            start = now()
            z = predict([dict(text=t) for t in texts[i:i+32]])
            elapsed = now()-start
            with (cache/f'r649_{i}.npy').open('xb') as g:
                np.save(g,z)
            print(json.dumps(dict(i=i,n=len(z),ns=elapsed,load=load if i==0 else 0)),file=f,flush=True)


if __name__=='__main__':
    encode(*map(Path,sys.argv[1:]))
