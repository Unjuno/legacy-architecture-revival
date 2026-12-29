"""Check extension decisions from archived numeric IDs without downloading text."""
import json
from pathlib import Path
from r621 import ROOT


def load(i):
    return json.loads((ROOT/f'results/r{i}/report.json').read_text())['report']


def metrics(truth,pred):
    assert len(truth)==len(pred)==768
    assert all(len(row)==len(set(row)) and 1<=len(row)<=3 for row in pred)
    hits = sum(len(set(a)&set(b)) for a,b in zip(truth,pred))
    return (sum(set(a)==set(b) for a,b in zip(truth,pred)),
            2*hits/(sum(map(len,truth))+sum(map(len,pred))))


def check():
    ref,a,b,c = map(load,[642,645,646,647])
    assert len(set(a['ids']))==1251 and len(set(b['long_ids']))==1279
    assert set(a['ids']).isdisjoint(b['long_ids'])
    old = set(a['old'])
    assert len(old)==190
    for name,p in a['outputs'].items():
        r = a['summary'][name]
        assert metrics(a['gold'],p)==(r['exact'],r['micro_f1'])
        assert sum(len(set(g)&set(v)-old) for g,v in zip(a['gold'],p))==r['novel_hits']
        assert sum(set(g)==set(v) and not set(g)<=old for g,v in zip(a['gold'],p))==r['novel_exact']
    for name,bank in b['banks'].items():
        counts = {k:v['size'] for k,v in b['banks'].items()}
        counts.update(two=[2]*768,oracle=list(map(len,b['gold'])))
        for key,n in counts.items():
            pred = [v[:size] for v,size in zip(bank['top'],n,strict=True)]
            exact,f1 = metrics(b['gold'],pred)
            assert b['summary'][name][key][::2]==[exact,f1]
    for name,row in c['rows'].items():
        r = c['summary'][name]
        assert metrics(ref['gold'],row['pred'])==(r['exact'],r['micro_f1'])
        assert len(row['labels'])==1251
        assert sum(g>=0 and g==v for g,v in zip(c['rows']['projected']['labels'],row['labels']))==r['hits']
        assert all(0<=v<190 for p in row['pred'] for v in p)
    print('Verified archived R645–647 decisions and all 24 ranking/size combinations')


if __name__=='__main__':
    check()
