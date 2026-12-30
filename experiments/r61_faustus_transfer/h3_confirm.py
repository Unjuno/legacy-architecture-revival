#!/usr/bin/env python3
"""R61 H3 confirmation batch-one worker: classical or R-GCN, fresh process."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,resource,sys,time,subprocess
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[2];REL=('parent_of','part_of','located_in','works_for');NODES=20
T0=time.perf_counter()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(z) for z in Path(p).read_text().splitlines() if z.strip()]
def graph(story):
 adj={r:{} for r in REL}
 for f in story['facts']:adj[f['relation']].setdefault(f['head'],[]).append(f['tail'])
 return adj
def classic(story,q):
 adj=graph(story);active={q['start']}
 for r in q['relations']:
  active={v for u in active for v in adj[r].get(u,())}
  if not active:break
 return int(q['target'] in active)
def tensors(story,q):
 import numpy as np
 names=sorted({v for f in story['facts'] for v in (f['head'],f['tail'])}|{q['start'],q['target']})
 if len(names)>NODES:raise ValueError('node cap exceeded')
 ix={v:i for i,v in enumerate(names)};x=np.zeros((NODES,18),np.float32);x[ix[q['start']],0]=1;x[ix[q['target']],1]=1;seq=np.zeros(16,np.float32)
 for j,r in enumerate(q['relations']):seq[j*4+REL.index(r)]=1
 x[:,2:]=seq;a=np.zeros((4,NODES,NODES),np.float32)
 for f in story['facts']:a[REL.index(f['relation']),ix[f['tail']],ix[f['head']]]=1
 return x,a,ix[q['start']],ix[q['target']]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--method',choices=('classical','rgcn'),required=True);ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--checkpoints',type=Path,required=True);ap.add_argument('--gate',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--registered-commit',required=True);a=ap.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.registered_commit or dirty:raise SystemExit('CLEAN_REGISTERED_COMMIT_REQUIRED')
 gate=json.loads(a.gate.read_text());dm=json.loads((a.data_dir/'data_manifest.json').read_text())
 if gate.get('decision')!='PASS_R61_DEV_ADEQUACY' or gate.get('authorized_hypotheses',{}).get('H3') is not True:raise SystemExit('H3_GATE_MISSING')
 if gate.get('h3_summary_sha256')!=sha(a.checkpoints/'summary.json'):raise SystemExit('CHECKPOINT_RUN_NOT_BOUND_TO_GATE')
 frozen=json.loads((a.checkpoints/'summary.json').read_text()).get('checkpoint_sha256',{})
 if dm.get('stage')!='CONFIRMATION_CREATED' or not dm.get('confirmation_created'):raise SystemExit('CONFIRMATION_NOT_CREATED')
 if a.out.exists():raise SystemExit('REFUSE_EXISTING_OUTPUT')
 stories=read(a.data_dir/'confirmation.jsonl');queries=[(s,q) for s in stories for q in s['queries']];ready=time.perf_counter();networks={};checkpoint_bytes={}
 if a.method=='rgcn':
  import torch
  torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
  sys.path.insert(0,str(ROOT/'experiments/r61_faustus_transfer'));from h3_dev import Net
  for seed in (17,23,41):
   path=a.checkpoints/f'rgcn_seed_{seed}.pt'
   if sha(path)!=frozen.get(str(seed)):raise SystemExit('CHECKPOINT_HASH_MISMATCH')
   checkpoint_bytes[str(seed)]=path.stat().st_size;net=Net();net.load_state_dict(torch.load(path,map_location='cpu',weights_only=True));net.eval();networks[seed]=net
 else:checkpoint_bytes={str(s):0 for s in (17,23,41)}
 model_ready=time.perf_counter();lat=[];pred=[];warmup_queries=queries[:100]
 if a.method=='classical':
  for story,q in warmup_queries:classic(story,q)
 else:
  for story,q in warmup_queries:
   x,ad,src,tgt=tensors(story,q);tx=torch.from_numpy(x).unsqueeze(0);ta=torch.from_numpy(ad).unsqueeze(0);ts=torch.tensor([src]);tt=torch.tensor([tgt])
   for net in networks.values():
    with torch.no_grad():net(tx,ta,ts,tt)
 for repeat in range(3):
  for story,q in queries:
   cluster=story['story_id'].split('-')[1][1:]
   if a.method=='classical':
    t=time.perf_counter_ns();p=classic(story,q);elapsed=time.perf_counter_ns()-t
    if repeat==0:pred.append({'story_id':story['story_id'],'query_id':q['query_id'],'cluster':cluster,'gold':int(q['answer']),'predicted':p})
    lat.append({'repeat':repeat,'story_id':story['story_id'],'query_id':q['query_id'],'cluster':cluster,'latency_ns':elapsed})
   else:
    for seed,net in networks.items():
     import torch
     t=time.perf_counter_ns();x,ad,src,tgt=tensors(story,q);tx=torch.from_numpy(x).unsqueeze(0);ta=torch.from_numpy(ad).unsqueeze(0);ts=torch.tensor([src]);tt=torch.tensor([tgt])
     with torch.no_grad():p=int(net(tx,ta,ts,tt).argmax(1).item())
     elapsed=time.perf_counter_ns()-t
     if repeat==0:pred.append({'seed':seed,'story_id':story['story_id'],'query_id':q['query_id'],'cluster':cluster,'gold':int(q['answer']),'predicted':p})
     lat.append({'seed':seed,'repeat':repeat,'story_id':story['story_id'],'query_id':q['query_id'],'cluster':cluster,'latency_ns':elapsed})
 a.out.mkdir(parents=True,exist_ok=False);(a.out/'predictions.jsonl').write_text(''.join(json.dumps(z,sort_keys=True)+'\n' for z in pred));(a.out/'latencies.jsonl').write_text(''.join(json.dumps(z,sort_keys=True)+'\n' for z in lat))
 maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024;report={'method':a.method,'registered_commit':head,'runner_sha256':sha(Path(__file__).resolve()),'gate_sha256':sha(a.gate),'data_manifest_sha256':sha(a.data_dir/'data_manifest.json'),'confirmation_sha256':dm['confirmation']['sha256'],'python':sys.version.split()[0],'platform':platform.platform(),'cpu_model':next((z.split(':',1)[1].strip() for z in Path('/proc/cpuinfo').read_text().splitlines() if z.startswith('model name')),'unknown'),'cpu_governor':next((p.read_text().strip() for p in Path('/sys/devices/system/cpu').glob('cpu0/cpufreq/scaling_governor')),'unavailable'),'threads':1,'batch_size':1,'dtype':'float32','torch':None if a.method=='classical' else str(torch.__version__),'backend':'native Python sets' if a.method=='classical' else 'PyTorch CPU','warmup_queries':len(warmup_queries),'timed_passes':3,'queries':len(queries),'prediction_rows':len(pred),'latency_rows':len(lat),'process_start_to_data_ready_seconds':ready-T0,'process_start_to_model_ready_seconds':model_ready-T0,'peak_rss_bytes':maxrss,'checkpoint_bytes':checkpoint_bytes,'model_weight_bytes':sum(checkpoint_bytes.values()) if a.method=='rgcn' else 0,'confirmation_scored':True}
 report['predictions_sha256']=sha(a.out/'predictions.jsonl');report['latencies_sha256']=sha(a.out/'latencies.jsonl');(a.out/'summary.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
