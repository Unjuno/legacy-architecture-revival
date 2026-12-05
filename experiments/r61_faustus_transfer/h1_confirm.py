#!/usr/bin/env python3
"""Locked R61 H1 confirmation scorer; only runs after committed dev gate."""
from __future__ import annotations
import argparse,hashlib,json,os,platform,random,subprocess,sys,time
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import joblib,numpy as np
ROOT=Path(__file__).resolve().parents[2];REL=('parent_of','part_of','located_in','works_for');SEEDS=(17,23,41)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(z) for z in Path(p).read_text().splitlines() if z.strip()]
def answers(stories,pred):
 out=[]
 for s,labels in zip(stories,pred):
  for q in s['queries']:
   active={q['start']}
   for r in q['relations']:active={f['tail'] for f in s['facts'] if labels.get(f['fact_id'])==r and f['head'] in active}
   out.append({'story_id':s['story_id'],'query_id':q['query_id'],'gold':int(q['answer']),'predicted':int(q['target'] in active)})
 return out
def clusters(rows):return [x['story_id'].split('-')[1][1:] for x in rows]
def cluster_ci(deltas,B=20000,seed=20261205):
 keys=sorted(deltas);rng=np.random.default_rng(seed);vals=np.empty(B)
 for i in range(B):
  ss=rng.choice(keys,size=len(keys),replace=True);vals[i]=np.mean([deltas[k] for k in ss])
 return [float(np.quantile(vals,.025)),float(np.quantile(vals,.975))]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--model-dir',type=Path,required=True);ap.add_argument('--teacher-run',type=Path,required=True);ap.add_argument('--gate',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--registered-commit',required=True);a=ap.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.registered_commit or dirty:raise SystemExit('CLEAN_REGISTERED_COMMIT_REQUIRED')
 gate=json.loads(a.gate.read_text());dm=json.loads((a.data_dir/'data_manifest.json').read_text())
 if gate.get('authorized_hypotheses',{}).get('H1') is not True or gate.get('decision')!='PASS_R61_DEV_ADEQUACY':raise SystemExit('H1_GATE_MISSING')
 if gate.get('h2_summary_sha256')!=sha(a.teacher_run/'summary.json'):raise SystemExit('TEACHER_RUN_NOT_BOUND_TO_GATE')
 if dm.get('stage')!='CONFIRMATION_CREATED' or not dm.get('confirmation_created'):raise SystemExit('CONFIRMATION_NOT_CREATED')
 if a.out.exists():raise SystemExit('REFUSE_EXISTING_OUTPUT')
 rows=read(a.data_dir/'confirmation.jsonl');facts=[f for s in rows for f in s['facts']];texts=[f['text'] for f in facts]
 sys.path.insert(0,str(ROOT/'experiments/r61_faustus_transfer'));import h2_dev
 t=time.perf_counter();emb,token_s,encoder_s,_,_=h2_dev.embed(texts,a.model_dir);embed_total=time.perf_counter()-t
 tmp=json.loads((ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json').read_text())['templates'];pred=[];factrows=[];qrows=[];n=len(facts)
 y=np.array([REL.index(f['relation']) for f in facts])
 for seed in SEEDS:
  clf=joblib.load(a.teacher_run/f'seed_{seed}'/'teacher.joblib');labs=clf.predict(emb);by=[];cur=0
  for s in rows:
   d={}
   for f in s['facts']:d[f['fact_id']]=REL[int(labs[cur])];cur+=1
   by.append(d)
  pred.append(by)
  for r in answers(rows,by):qrows.append({'seed':seed,'method':'B','cluster':r['story_id'].split('-')[1][1:],**r})
  for i,f in enumerate(facts):factrows.append({'seed':seed,'fact_id':f['fact_id'],'gold':int(y[i]),'predicted':int(labs[i])})
 # Fixed exact-cue A uses only template 8; O is the exact typed-graph ceiling.
 A=[];O=[]
 for s in rows:
  da={};do={}
  for f in s['facts']:
   hit=None
   for r in REL:
    if f['text']==tmp[r][8].format(head=f['head'],tail=f['tail']):hit=r
   da[f['fact_id']]=hit;do[f['fact_id']]=f['relation']
  A.append(da);O.append(do)
 for method,labels in [('A',A),('O',O)]:
  for r in answers(rows,labels):qrows.append({'seed':0,'method':method,'cluster':r['story_id'].split('-')[1][1:],**r})
 a.out.mkdir(parents=True,exist_ok=False);(a.out/'query_predictions.jsonl').write_text(''.join(json.dumps(z,sort_keys=True)+'\n' for z in qrows));(a.out/'fact_predictions.jsonl').write_text(''.join(json.dumps(z,sort_keys=True)+'\n' for z in factrows))
 # Paired B-A effect is seed-averaged within each of the 20 generation clusters.
 bm={};am={};
 for z in qrows:
  if z['method']=='B':bm.setdefault(z['cluster'],[]).append(int(z['gold']==z['predicted']))
  if z['method']=='A':am.setdefault(z['cluster'],[]).append(int(z['gold']==z['predicted']))
 delta={k:float(np.mean(bm[k])-np.mean(am[k])) for k in sorted(bm)}
 acc={m:float(np.mean([z['gold']==z['predicted'] for z in qrows if z['method']==m])) for m in ('B','A','O')};ci=cluster_ci(delta)
 report={'status':'R61_H1_CONFIRMATION','registered_commit':head,'scorer_sha256':sha(Path(__file__).resolve()),'gate_sha256':sha(a.gate),'data_manifest_sha256':sha(a.data_dir/'data_manifest.json'),'confirmation_sha256':dm['confirmation']['sha256'],'teacher_model_artifacts_sha256':sha(ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json'),'confirmation_stories':len(rows),'queries':len(rows)*2,'facts':len(facts),'teacher_answer_accuracy':acc['B'],'exact_cue_answer_accuracy':acc['A'],'oracle_answer_accuracy':acc['O'],'gain_B_minus_A':acc['B']-acc['A'],'gain_cluster_bootstrap_95ci':ci,'bootstrap_draws':20000,'bootstrap_seed':20261205,'h1_pass':bool(acc['B']>=.95 and acc['B']-acc['A']>=.05 and ci[0]>0 and acc['O']==1.0),'encoder_total_seconds':embed_total,'tokenization_seconds':token_s,'encoder_forward_seconds':encoder_s,'batch_size':32,'threads':1,'provider':'ONNXRuntime CPUExecutionProvider','raw_text_saved':False,'confirmation_scored':True}
 report['query_predictions_sha256']=sha(a.out/'query_predictions.jsonl');report['fact_predictions_sha256']=sha(a.out/'fact_predictions.jsonl');(a.out/'summary.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
