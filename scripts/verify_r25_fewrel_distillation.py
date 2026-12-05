#!/usr/bin/env python3
"""Independent replay of R25 FewRel held-out predictions and H2 statistics."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, resource, sys, time
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.special import softmax

ROOT=Path(__file__).resolve().parents[1]
R22=ROOT/'results/fewrel_hdc_20261205_r1/train_only.json';R23=ROOT/'results/fewrel_positional_hdc_20261205_r1/train_only.json';R24=ROOT/'results/fewrel_minilm_hdc_20261205_r1/train_only.json'
MAN=ROOT/'experiments/r25_fewrel_distillation/source_manifest.json';MODEL_MAN=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json'
SEED=25012025;P=32768;WORD_P=16384

def sha(b):return hashlib.sha256(b).hexdigest()
def idhash(ids):return sha('\n'.join(sorted(ids)).encode())
def blob(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def render(x):
 t=x['tokens'];h=x['h'][2][0];q=x['t'][2][0];hs,he=min(h),max(h)+1;qs,qe=min(q),max(q)+1
 if max(hs,qs)<min(he,qe):raise ValueError('overlapping entity spans')
 z=[]
 for i,w in enumerate(t):
  if i==hs:z.append('[HEAD]')
  if i==qs:z.append('[TAIL]')
  z.append(str(w))
  if i+1==he:z.append('[/HEAD]')
  if i+1==qe:z.append('[/TAIL]')
 return ' '.join(z)
def hashfeatures(text):
 w=text.lower().split();f=[]
 for n in range(2,6):f.extend(('w'+str(n)+':'+' '.join(w[i:i+n]),1.) for i in range(len(w)-n+1))
 c=' '.join(w)
 for n in range(3,6):f.extend(('c'+str(n)+':'+c[i:i+n],.5) for i in range(len(c)-n+1))
 a={}
 for s,v in f:
  d=hashlib.sha256(s.encode()).digest();ix=int.from_bytes(d[:8],'little')%WORD_P+(0 if s[0]=='w' else WORD_P);a[ix]=a.get(ix,0.)+v*(1. if d[8]&1 else -1.)
 norm=np.sqrt(sum(v*v for v in a.values())) or 1.
 return {k:v/norm for k,v in a.items() if v}
def smat(texts):
 r=[];c=[];v=[]
 for i,s in enumerate(texts):
  for j,x in hashfeatures(s).items():r.append(i);c.append(j);v.append(x)
 return coo_matrix((np.asarray(v,np.float32),(r,c)),shape=(len(texts),P)).tocsr()
def embed_independent(texts,model_dir):
 manifest=json.loads(MODEL_MAN.read_text());
 import onnxruntime as ort
 from tokenizers import Tokenizer
 names={a['path']:a for a in manifest['artifacts']}
 for rel,a in names.items():
  p=model_dir/rel;b=p.read_bytes()
  if len(b)!=a['size_bytes'] or sha(b)!=a['sha256']:raise RuntimeError(f'artifact mismatch {rel}')
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 sess=ort.InferenceSession(str(model_dir/'onnx/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(model_dir/'tokenizer.json'));tok.enable_truncation(max_length=128)
 names={x.name:x.type for x in sess.get_inputs()};out=sess.get_outputs()[0].name;parts=[]
 for start in range(0,len(texts),32):
  enc=tok.encode_batch(texts[start:start+32]);mx=max(map(lambda e:len(e.ids),enc));ids=np.zeros((len(enc),mx),np.int64);att=np.zeros_like(ids);typ=np.zeros_like(ids)
  for i,e in enumerate(enc):ids[i,:len(e.ids)]=e.ids;att[i,:len(e.ids)]=e.attention_mask;typ[i,:len(e.ids)]=e.type_ids
  feed={}
  for name,val in [('input_ids',ids),('attention_mask',att),('token_type_ids',typ)]:
   if name in names:feed[name]=val if 'int64' in names[name] else val.astype(np.int32)
  z=sess.run([out],feed)[0]
  if z.ndim==3:
   mask=att[:,:,None].astype(z.dtype);z=(z*mask).sum(1)/np.maximum(mask.sum(1),1e-9)
  if z.shape[1]!=384:raise RuntimeError('embedding dimension mismatch')
  z=z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12);parts.append(z.astype(np.float32))
 return np.concatenate(parts)
def hierarchical_bootstrap(y,pt,ps,rel,draws=10000,seed=25012026):
 by={r:np.flatnonzero(rel==r) for r in sorted(set(rel))};rng=np.random.Generator(np.random.PCG64(seed));vals=np.empty(draws)
 for j in range(draws):
  a=[];b=[]
  for r,ix in by.items():
   q=rng.choice(ix,len(ix),replace=True);a.extend((pt[q]==y[q]).tolist());b.extend((ps[q]==y[q]).tolist())
  vals[j]=np.mean(np.array(b))-np.mean(np.array(a))
 return {'mean':float(np.mean(ps==y)-np.mean(pt==y)),'ci95':[float(np.quantile(vals,.025)),float(np.quantile(vals,.975))],'draws':draws,'seed':seed,'unit':'relation-stratified source instance'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);p.add_argument('--model-dir',type=Path,default=Path('/tmp/legacy_r18_minilm_model'));p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 start=time.perf_counter();src=json.loads(MAN.read_text());raw=a.data.read_bytes()
 if sha(MAN.read_bytes())!=json.loads((a.result_dir/'train_only.json').read_text()).get('source_manifest_sha256'):raise RuntimeError('source manifest hash mismatch')
 if blob(raw)!=src['train_blob_sha1'] or sha(raw)!=src['train_sha256']:raise RuntimeError('source payload mismatch')
 if sha(MODEL_MAN.read_bytes())!=src['model_manifest_sha256']:raise RuntimeError('model manifest mismatch')
 for path,key in ((R22,'r22_archive_sha256'),(R23,'r23_archive_sha256'),(R24,'r24_archive_sha256')):
  if sha(path.read_bytes())!=src[key]:raise RuntimeError(f'previous result archive mismatch: {path.name}')
 prev=[json.loads(x.read_text()) for x in (R22,R23,R24)];excluded=set(prev[0]['source_instances'])|set(prev[1]['source_ids'])|set(prev[2]['source_ids'])
 data=json.loads(raw);rows={r:[render(x) for x in items] for r,items in sorted(data.items())};train=[];ev=[]
 for rel in sorted(rows):
  ids=[i for i in range(len(rows[rel])) if f'{rel}:{i}' not in excluded];rank=sorted(ids,key=lambda i:hashlib.sha256(f'{SEED}|{rel}:{i}'.encode()).digest());cut=int(.8*len(rank));train += [(rel,i) for i in rank[:cut]];ev += [(rel,i) for i in rank[cut:]]
 allids=[f'{r}:{i}' for r,i in train+ev]
 if set(allids)&excluded:raise RuntimeError('prior episode contamination')
 res=json.loads((a.result_dir/'train_only.json').read_text());meta=json.loads((a.result_dir/'model.json').read_text());ids=[f'{r}:{i}' for r,i in ev]
 if ids!=res['evaluation_ids'] or ids!=meta['evaluation_ids'] or idhash(excluded)!=res['excluded_ids_sha256']:raise RuntimeError('split manifest mismatch')
 if [f'{r}:{i}' for r,i in train]!=res['train_ids']:raise RuntimeError('training split mismatch')
 folds=np.full(len(train),-1,np.int8)
 for relation in sorted(rows):
  ix=[j for j,(rr,ii) in enumerate(train) if rr==relation];ranked=sorted(ix,key=lambda z:hashlib.sha256(f'{SEED+1}|{train[z][0]}:{train[z][1]}'.encode()).digest())
  for j,z in enumerate(ranked):folds[z]=j%5
 if folds.tolist()!=res['fold_id'] or np.any(folds<0):raise RuntimeError('OOF fold assignment mismatch')
 labels={r:j for j,r in enumerate(sorted(rows))};y=np.array([labels[r] for r,i in ev]);rel=np.array([r for r,i in ev]);texts=[rows[r][i] for r,i in ev]
 X=smat(texts);preds={}
 for kind in ('student_distilled','student_hard'):
  m=np.load(a.result_dir/f'{kind}.npz');preds[kind]=np.argmax(np.asarray(X@m['coef'].T)+m['intercept'],axis=1)
 Et=embed_independent(texts,a.model_dir);m=np.load(a.result_dir/'teacher_head.npz');preds['teacher']=np.argmax(Et@m['coef'].T+m['intercept'],axis=1)
 bench=json.loads((a.result_dir/'cold_benchmark.json').read_text());bt={x['replicate']:x for x in bench if x['kind']=='teacher'};bs={x['replicate']:x for x in bench if x['kind']=='student_distilled'}
 if sorted(bt)!=list(range(5)) or sorted(bs)!=list(range(5)):raise RuntimeError('missing cold benchmark replicates')
 online_teacher=np.asarray(bt[0]['predictions'],dtype=np.int64)
 if any(x['predictions']!=online_teacher.tolist() for x in bt.values()):raise RuntimeError('teacher cold-run predictions are not deterministic')
 checks={'student_distilled':bool(preds['student_distilled'].tolist()==res['predictions']['student_distilled']),'student_hard':bool(preds['student_hard'].tolist()==res['predictions']['student_hard']),'teacher_online_vs_cold_worker':bool(preds['teacher'].tolist()==online_teacher.tolist()),'teacher_offline_train_output_matches_online':bool(online_teacher.tolist()==res['predictions']['teacher'])}
 if not all(v for k,v in checks.items() if k!='teacher_offline_train_output_matches_online'):raise RuntimeError(f'prediction mismatch {checks}')
 raw_teacher_mismatches=int(np.sum(online_teacher!=np.asarray(res['predictions']['teacher'],dtype=np.int64)))
 ydiff=hierarchical_bootstrap(y,online_teacher,preds['student_distilled'],rel)
 for kind,prd in [('teacher',preds['teacher']),('student_distilled',preds['student_distilled'])]:
  for x in (bt if kind=='teacher' else bs).values():
   if x['predictions']!=prd.tolist():raise RuntimeError(f'cold-run output mismatch {kind}')
 ratios=np.array([bt[i]['end_to_end_path_seconds']/bs[i]['end_to_end_path_seconds'] for i in range(5)]);rng=np.random.Generator(np.random.PCG64(25012027));boot=np.array([np.mean(rng.choice(ratios,5,replace=True)) for _ in range(10000)])
 speed={'mean':float(np.mean(ratios)),'ci95':[float(np.quantile(boot,.025)),float(np.quantile(boot,.975))],'paired_run_ratios':ratios.tolist(),'draws':10000,'seed':25012027,'bootstrap_clusters':5}
 md=(a.result_dir/'inference_metadata.json').stat().st_size
 teacher_bytes=sum(x['bytes'] for x in res['model_artifacts'].values())+(a.result_dir/'teacher_head.npz').stat().st_size+md;student_bytes=(a.result_dir/'student_distilled.npz').stat().st_size+md
 fitting_ok=bool(res['soft_optimizer']['success']) and not res['teacher_fit_warnings'] and not res['hard_fit_warnings'] and not any(f['warnings'] for f in res['fold_records'])
 if not fitting_ok:decision='NOT_RUN_INVALID_FIT'
 elif ydiff['ci95'][1]<=-.01 or speed['ci95'][1]<2 or student_bytes>teacher_bytes:decision='FAIL'
 elif ydiff['ci95'][0]>-.01 and speed['ci95'][0]>=2:decision='UNCERTAIN_RSS_NOT_VALIDLY_MEASURED'
 else:decision='UNCERTAIN'
 report={'audit':'PASS_ONLINE_REPLAY_WITH_RAW_BATCH_CONTEXT_DIVERGENCE' if raw_teacher_mismatches else 'PASS_R25_INDEPENDENT_REPLAY','verifier_sha256':sha(Path(__file__).read_bytes()),'split_ids_and_exclusions':'PASS','fold_assignments':'PASS','heldout_predictions':checks,'teacher_online_minus_raw_prediction_count':raw_teacher_mismatches,'teacher_accuracy_raw_mixed_train_eval_batches':float(np.mean(np.asarray(res['predictions']['teacher'])==y)),'teacher_accuracy_deployment_eval_batches':float(np.mean(online_teacher==y)),'fit_validity':fitting_ok,'accuracy':{'teacher_deployment_eval_batches':float(np.mean(online_teacher==y)),'student_distilled':float(np.mean(preds['student_distilled']==y)),'student_hard':float(np.mean(preds['student_hard']==y))},'student_minus_teacher':ydiff,'teacher_over_student_cold_path_speed_ratio':speed,'serialized_bytes':{'teacher_model_plus_head_plus_metadata':teacher_bytes,'student_distilled_plus_metadata':student_bytes},'rss_measurement_status':'INVALID_INHERITED_RUSAGE_SELF_HIGHWATER; identical values in independent children contradicted observed worker RSS; excluded from H2 decision','H2_decision':decision,'H2_failure_basis':'accuracy noninferiority upper 95% bound is below -1 pp' if decision=='FAIL' and ydiff['ci95'][1]<=-.01 else None,'elapsed_seconds':time.perf_counter()-start}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
