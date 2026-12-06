#!/usr/bin/env python3
"""Train-only diagnostic of the failed R63 H3 comparator adequacy gate."""
import argparse,hashlib,json,random
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import joblib
REL=('contains','precedes','assigned_to','derived_from')
RIX={r:i for i,r in enumerate(REL)}

def read(path):return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def vector(row,q):
    entities=sorted(row['entities']);ix={e:i for i,e in enumerate(entities)}
    adj=np.zeros((4,14,14),np.float32)
    for f in row['facts']:adj[RIX[f['relation']],ix[f['source']],ix[f['target']]]=1.
    base=np.zeros(796,np.float32);base[:784]=adj.reshape(-1);off=784
    for r in (row['rule']['body1'],row['rule']['body2'],row['rule']['head']):
        base[off+RIX[r]]=1.;off+=4
    x=np.zeros(828,np.float32);x[:796]=base;off=796
    x[off+RIX[q['predicate']]]=1.;off+=4;x[off+ix[q['source']]]=1.;off+=14;x[off+ix[q['target']]]=1.
    return x
def split(rows):
    cells=defaultdict(list)
    for i,r in enumerate(rows):cells[(r['schema_id'],r['path_orientation'])].append(i)
    rng=random.Random(631011);held=set()
    for key in sorted(cells):
        ix=sorted(cells[key]);rng.shuffle(ix);held.update(ix[:50])
    return held
def summarize(y,pred):
    y=np.asarray(y,bool);pred=np.asarray(pred,bool)
    return {'count':len(y),'accuracy':float(np.mean(y==pred)),
      'gold_true':int(y.sum()),'gold_false':int((~y).sum()),
      'pred_true':int(pred.sum()),'pred_false':int((~pred).sum()),
      'tp':int(np.sum(y&pred)),'tn':int(np.sum(~y&~pred)),
      'fp':int(np.sum(~y&pred)),'fn':int(np.sum(y&~pred))}
def main():
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--run-dir',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    rows=read(a.train);held=split(rows);fit_ix=[i for i in range(len(rows)) if i not in held]
    data={'fit':defaultdict(list),'held':defaultdict(list)}
    nonzeros=[]
    for i,row in enumerate(rows):
        part='held' if i in held else 'fit'
        for q in row['queries']:
            x=vector(row,q);y=q['answer']=='TRUE';data[part]['x'].append(x);data[part]['y'].append(y)
            data[part]['cell'].append(f"schema_{row['schema_id']}|{row['path_orientation']}")
            nonzeros.append(int(np.count_nonzero(x)))
    result={'status':'DESCRIPTIVE_TRAIN_ONLY_GATE_DIAGNOSTIC','train_sha256':sha(a.train),
      'gate_split_seed':631011,'fit_rows':len(fit_ix),'held_rows':len(held),
      'feature_dimension':828,'nonzero_features':{'min':min(nonzeros),'max':max(nonzeros),'mean':float(np.mean(nonzeros))},
      'systems':{}}
    for seed in ('11','23','37'):
        model=joblib.load(Path(a.run_dir)/'models'/f'gate_seed{seed}.joblib')
        metrics={}
        by_cell={}
        for part in ('fit','held'):
            X=np.asarray(data[part]['x'],np.float32);y=np.asarray(data[part]['y'],bool)
            pred=model.predict(X).astype(bool);metrics[part]=summarize(y,pred)
            keys=data[part]['cell'];by_cell[part]={}
            for key in sorted(set(keys)):
                mask=np.asarray([x==key for x in keys])
                by_cell[part][key]=summarize(y[mask],pred[mask])
        metrics['by_schema_orientation']=by_cell
        result['systems'][seed]=metrics
    Path(a.output).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':result['status'],'fit':{s:r['fit']['accuracy'] for s,r in result['systems'].items()},'held':{s:r['held']['accuracy'] for s,r in result['systems'].items()}},sort_keys=True))
if __name__=='__main__':main()
