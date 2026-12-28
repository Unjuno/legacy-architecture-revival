"""Independent full-bank loss and tie audit."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r350 import votes


def audit(root):
    workers = json.loads((root/'meta.json').read_text())['runs']
    keys = {(a,i) for a in 'UFB' for i in range(3)}
    assert len(workers)==27
    assert {(w['arm'],w['rep'],w['seed']) for w in workers} == {
        (*key,s) for key in keys for s in range(38101,38104)}
    assert all(w['graphs']==160675 and w['catalogue_bytes']==13505068
               and w['peak_kib']>0 for w in workers)
    stats = {a:dict(optimal=0,different_tie=0) for a in 'UFB'}
    lengths = np.array([(q+1).bit_length()-1 for q in range(511)])
    with gzip.open(root/'tasks.jsonl.gz') as f, gzip.open('results/r381/tasks.jsonl.gz') as g:
        for n,(line,original) in enumerate(zip(f,g,strict=True),1):
            row,ref = map(json.loads,(line,original))
            assert row['key']==ref['key']
            old = ref['F']
            bank = np.frombuffer(bytes.fromhex(old['pool']),np.uint8).reshape(1024,12)
            ids,y = np.array(old['trace']).T
            loss = np.array(ref['w'])[lengths[ids]] @ (votes(bank[:,1:])[ids]!=y[:,None])
            assert loss.min()>=old['cost']
            assert len(row['runs'])==9 and {(z['arm'],z['rep']) for z in row['runs']}==keys
            counts = {}
            for z in row['runs']:
                a = z['arm']
                idx = dict(U=-1,F=0,B=int(loss.argmin()))[a]
                assert z['index']==idx and z['upper']==(-1 if idx<0 else loss[idx])
                assert 0<=z['seed_ns']<=z['build']
                assert z['total']==sum(z[k] for k in ('retrieval','selection','build','execute'))
                assert counts.setdefault(a,z['visits'])==z['visits']
                if not z['rep'] and z['upper']==old['cost']:
                    stats[a]['optimal']+=1
                    stats[a]['different_tie']+=bank[idx,1:].tobytes().hex()!=old['model']
            assert counts['B']<=counts['F']<=counts['U']
    assert n==384
    return stats


if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
