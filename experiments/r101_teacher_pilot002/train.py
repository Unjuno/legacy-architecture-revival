"""Fit pilot-002 teachers only after the independent label audit passes."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, resource, sys, time
import subprocess
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from experiments.r101_teacher_pilot002.label_inputs import read_jsonl
from experiments.r101_teacher_pilot002.model import QueryRelationalTeacher, collate
from experiments.r101_teacher_pilot002.source_guard import verify_frozen_source

MODEL_SEEDS=(52001,52003,52007); MAX_EPOCHS=60; PATIENCE=8; BATCH=8; CAP=14400

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def cpu_quota():
    try:return Path('/sys/fs/cgroup/cpu.max').read_text().strip()
    except OSError:return None

def load_split(root,ps,split):
    p=root/f'program_{ps}'
    req=list(read_jsonl(p/f'{split}_requests.jsonl')); tg=list(read_jsonl(p/f'{split}_targets.jsonl'))
    tmap={x['graph_id']:{y['query_id']:float(y['answer']) for y in x['targets']} for x in tg}
    if len(req)!=800 or len(tmap)!=800:raise ValueError('expected 800 graph clusters')
    clusters=[]
    for graph in req:
        qs=graph['queries']; ys=tmap[graph['graph_id']]
        if len(qs)!=20 or set(q['query_id'] for q in qs)!=set(ys):raise ValueError('query target mismatch')
        clusters.append((graph,[ys[q['query_id']] for q in qs]))
    return clusters

def batchify(clusters, indices):
    graphs=[clusters[i][0] for i in indices]; queries=[]; labels=[]
    for gi,(graph,ys) in enumerate([clusters[i] for i in indices]):
        for q,y in zip(graph['queries'],ys):
            queries.append((gi,q['source'],q['relation'],q['target']));labels.append(y)
    return collate(graphs,queries),torch.tensor(labels,dtype=torch.float32)

def evaluate_loss(model,clusters):
    model.eval();total=0.;count=0
    with torch.inference_mode():
        for st in range(0,len(clusters),BATCH):
            batch,y=batchify(clusters,range(st,min(st+BATCH,len(clusters))))
            z=model(*batch);total+=float(F.binary_cross_entropy_with_logits(z,y,reduction='sum'));count+=y.numel()
    return total/count

def train(data:Path,audit:Path,out:Path):
    verify_frozen_source(data)
    if out.exists() and any(out.iterdir()):raise FileExistsError('training output directory is nonempty')
    am=json.loads(audit.read_text());lm=json.loads((data/'label_manifest.json').read_text())
    if am.get('status')!='PASS' or am.get('errors') or am.get('label_manifest_sha256')!=sha(data/'label_manifest.json'):
        raise RuntimeError('current independent label audit required')
    if am.get('input_manifest_sha256')!=sha(data/'input_manifest.json'):raise RuntimeError('input hash mismatch')
    out.mkdir(parents=True,exist_ok=True);torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
    start_cpu=time.process_time();start_wall=time.time();records=[]
    for ps in (404,505,606):
        fit=load_split(data,ps,'fit');dev=load_split(data,ps,'development')
        for seed in MODEL_SEEDS:
            random.seed(seed);np.random.seed(seed%(2**32));torch.manual_seed(seed)
            model=QueryRelationalTeacher();opt=torch.optim.AdamW(model.parameters(),lr=1e-3,weight_decay=1e-4)
            best,best_loss,best_epoch,stale=None,float('inf'),0,0;history=[];fit_start=time.process_time()
            try:
                for epoch in range(1,MAX_EPOCHS+1):
                    model.train();order=list(range(len(fit)));random.Random(seed*1000+epoch).shuffle(order)
                    total=0.;num=0
                    for st in range(0,len(order),BATCH):
                        ix=order[st:st+BATCH];batch,y=batchify(fit,ix)
                        opt.zero_grad(set_to_none=True);z=model(*batch)
                        loss=F.binary_cross_entropy_with_logits(z,y);loss.backward();opt.step()
                        total+=float(loss.detach())*y.numel();num+=y.numel()
                        if time.process_time()-start_cpu>CAP:raise RuntimeError('four-hour CPU cap exceeded')
                    val=evaluate_loss(model,dev)
                    if time.process_time()-start_cpu>CAP:raise RuntimeError('four-hour CPU cap exceeded during development scoring')
                    history.append({'epoch':epoch,'fit_bce':total/num,'dev_bce':val})
                    if val<best_loss-1e-10:
                        best_loss,best_epoch,stale=val,epoch,0
                        best={k:v.detach().cpu().clone() for k,v in model.state_dict().items()}
                    else:
                        stale+=1
                        if stale>=PATIENCE:break
                if best is None:raise RuntimeError('no selected checkpoint')
            except BaseException:
                part=out/'partial';part.mkdir(exist_ok=True)
                (part/f'p{ps}_s{seed}.json').write_text(json.dumps({'status':'INTERRUPTED_OR_FAILED','history':history,'cpu_seconds':time.process_time()-fit_start},indent=2)+'\n')
                raise
            model.load_state_dict(best);pdir=out/f'program_{ps}';pdir.mkdir(exist_ok=True)
            ck=pdir/f'model_seed_{seed}.pt';torch.save(best,ck)
            records.append({'program_seed':ps,'model_seed':seed,'selected_epoch':best_epoch,'epochs':len(history),
                            'dev_bce':best_loss,'process_cpu_seconds':time.process_time()-fit_start,
                            'parameters':sum(p.numel() for p in model.parameters()),'checkpoint':str(ck.relative_to(out)),
                            'checkpoint_bytes':ck.stat().st_size,'checkpoint_sha256':sha(ck),'history':history})
    report={'study_id':'R101_TEACHER_DEPTH_PILOT_002','status':'FIT_COMPLETE','input_manifest_sha256':sha(data/'input_manifest.json'),
            'label_manifest_sha256':sha(data/'label_manifest.json'),'label_audit_sha256':sha(audit),
            'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
            'source_files_sha256':{p:sha(p) for p in ('experiments/r101_teacher_pilot002/model.py',
                'experiments/r101_teacher_pilot002/train.py','experiments/r101_teacher_pilot002/mechanics.py')},
            'python':sys.version,'platform':platform.platform(),'torch':torch.__version__,'numpy':np.__version__,
            'visible_cpus':os.cpu_count(),'cpu_quota':cpu_quota(),'device':'cpu','precision':'FP32','threads':1,
            'wall_seconds':time.time()-start_wall,'process_cpu_seconds':time.process_time()-start_cpu,
            'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'models':records}
    (out/'training_report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',required=True);ap.add_argument('--audit',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    train(Path(a.data),Path(a.audit),Path(a.out))
if __name__=='__main__':main()
