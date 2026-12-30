#!/usr/bin/env python3
"""Train the preregistered R68 MLP on train rows only; never reads oracle tables."""
import argparse, hashlib, json, os, random, sys, time
from pathlib import Path
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np
import torch
from torch import nn
from model import PathQueryMLP
from path_features import row_features

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def matrix(rows):
    xs=[]; ys=[]; clusters=[]
    for row in rows:
        x=row_features(row)
        xs.append(x); ys.extend(float(q['answer']=='TRUE') for q in row['queries']); clusters.extend([row['cluster_id']]*len(row['queries']))
    return np.concatenate(xs,axis=0),np.asarray(ys,dtype=np.float32),clusters

def score(model,x,y,clusters):
    model.eval()
    with torch.no_grad():
        logits=model(torch.from_numpy(x)); loss=nn.functional.binary_cross_entropy_with_logits(logits,torch.from_numpy(y)).item(); pred=(logits>=0).numpy()
    grouped={}
    for right,c in zip(pred==y,clusters):
        cell=grouped.setdefault(c,[0,0]);cell[0]+=int(right);cell[1]+=1
    ca=[float(n/k) for n,k in grouped.values()]
    return {'bce':float(loss),'accuracy':float(np.mean(pred==y)),'cluster_accuracy':ca,'predictions':[bool(v) for v in pred]}

def main():
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--development',required=True);p.add_argument('--config',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    cfg=json.loads(Path(a.config).read_text());train_rows=read(a.train);dev_rows=read(a.development);out=Path(a.output)
    if out.exists() and any(out.iterdir()): raise FileExistsError(out)
    (out/'models').mkdir(parents=True,exist_ok=True);torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
    X,Y,_=matrix(train_rows);Xd,Yd,Cd=matrix(dev_rows);xt=torch.from_numpy(X);yt=torch.from_numpy(Y);results={};wall=time.perf_counter()
    for seed in cfg['mlp']['seeds']:
        random.seed(seed);np.random.seed(seed);torch.manual_seed(seed);model=PathQueryMLP(cfg['mlp']['hidden_width']);opt=torch.optim.Adam(model.parameters(),lr=cfg['mlp']['learning_rate'],betas=(0.9,0.999),eps=1e-8,weight_decay=cfg['mlp']['weight_decay']);epochs=[];start=time.perf_counter()
        for epoch in range(cfg['mlp']['epochs']):
            model.train();rng=np.random.default_rng(seed*1000+epoch);ix=np.arange(len(Y));rng.shuffle(ix);losses=[]
            for begin in range(0,len(ix),cfg['mlp']['batch_queries']):
                batch=ix[begin:begin+cfg['mlp']['batch_queries']];opt.zero_grad(set_to_none=True);logits=model(xt[batch]);loss=nn.functional.binary_cross_entropy_with_logits(logits,yt[batch]);loss.backward();opt.step();losses.append(float(loss.detach()))
            dev=score(model,Xd,Yd,Cd);epochs.append({'epoch':epoch+1,'train_bce':float(np.mean(losses)),'development_bce':dev['bce'],'development_accuracy':dev['accuracy']})
        train=score(model,X,Y,[row['cluster_id'] for row in train_rows for _ in row['queries']]);dev=score(model,Xd,Yd,Cd);ckpt=out/'models'/f'mlp_seed{seed}.pt';torch.save(model.state_dict(),ckpt)
        results[str(seed)]={'parameters':sum(p.numel() for p in model.parameters()),'epochs':epochs,'selected_epoch':cfg['mlp']['epochs'],'fit_seconds':time.perf_counter()-start,'train':{k:v for k,v in train.items() if k not in ('cluster_accuracy','predictions')},'development':{k:v for k,v in dev.items() if k!='predictions'},'development_predictions':['TRUE' if x else 'FALSE' for x in dev['predictions']],'checkpoint_bytes':ckpt.stat().st_size}
    report={'study_id':'R68','status':'MLP_FIT_DEV_SCORED','config_sha256':sha(a.config),'train_sha256':sha(a.train),'development_sha256':sha(a.development),'source_sha256':{str(Path(__file__).name):sha(Path(__file__)),str(Path(__file__).with_name('model.py').name):sha(Path(__file__).with_name('model.py')),str(Path(__file__).with_name('path_features.py').name):sha(Path(__file__).with_name('path_features.py'))},'torch':torch.__version__,'numpy':np.__version__,'device':'cpu','precision':'FP32','thread_count':torch.get_num_threads(),'seeds':results,'fit_wall_seconds':time.perf_counter()-wall}
    (out/'mlp_training.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R68','status':report['status'],'development_accuracy':{s:v['development']['accuracy'] for s,v in results.items()}},sort_keys=True))
if __name__=='__main__':main()
