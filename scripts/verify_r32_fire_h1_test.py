#!/usr/bin/env python3
"""Independent one-time R32 H1 public-test prediction/bootstrap audit."""
from __future__ import annotations
import argparse,hashlib,json,time,warnings
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[1];SOURCE=ROOT/'experiments/r32_fire/source_manifest.json';MODEL=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json';DIM=2048;B=10000;SEED=3202512
def digest(b):return hashlib.sha256(b).hexdigest()
def file_hash(p):return digest(Path(p).read_bytes())
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def source_rows(p,k,m):
 b=Path(p).read_bytes();got={'bytes':len(b),'git_blob_sha1':blob(b),'sha256':digest(b)};expected={'bytes':m[f'{k}_bytes'],'git_blob_sha1':m[f'{k}_git_blob_sha1'],'sha256':m[f'{k}_sha256']}
 if got!=expected or expected['sha256'] is None:raise SystemExit(k+' source integrity failed before parsing')
 return json.loads(b),got
def group(tokens):return digest(' '.join(' '.join(str(t) for t in tokens).lower().split()).encode())
def marked(tokens,h,t):
 bef={};aft={}
 for role,e in [('HEAD',h),('TAIL',t)]:
  bef.setdefault(e['start'],[]).append((0 if role=='HEAD' else 1,f'__{role}_{e["type"]}_START__'));aft.setdefault(e['end'],[]).append((0 if role=='TAIL' else 1,f'__{role}_END__'))
 result=[]
 for i in range(len(tokens)+1):
  result.extend(v for _,v in sorted(bef.get(i,[])))
  if i<len(tokens):result.append(str(tokens[i]))
  result.extend(v for _,v in sorted(aft.get(i+1,[])))
 return ' '.join(result)
def pairs(rows,order):
 ci={v:i for i,v in enumerate(order)};texts=[];gold=[];groups=[];ids=[]
 for ri,row in enumerate(rows):
  ents=row['entities'];g=group(row['tokens']);lab={}
  for rel in row['relations']:
   if rel['type'] not in ci:raise SystemExit('relation label outside frozen vocabulary')
   lab.setdefault((rel['head'],rel['tail']),set()).add(ci[rel['type']])
  for h,eh in enumerate(ents):
   for t,et in enumerate(ents):
    y=np.zeros(len(order),np.uint8)
    for ix in lab.get((h,t),()):y[ix]=1
    texts.append(marked(row['tokens'],eh,et));gold.append(y);groups.append(g);ids.append([ri,h,t])
 return texts,np.stack(gold),np.asarray(groups),ids
def lexical(text):
 w=text.lower().split();v=np.zeros(DIM,np.int16);fs=[]
 for n in range(1,4):
  for i in range(max(0,len(w)-n+1)):fs.append('w'+str(n)+':'+' '.join(w[i:i+n]))
 s=' '.join(w)
 for n in range(2,5):
  for i in range(max(0,len(s)-n+1)):fs.append('c'+str(n)+':'+s[i:i+n])
 for f in fs:
  q=hashlib.blake2b(f.encode(),digest_size=16).digest();ix=int.from_bytes(q[:8],'little')%DIM;v[ix]+=1 if q[8]&1 else -1
 return np.where(v>=0,1,-1).astype(np.int8)
def lexical_matrix(x):return np.stack([lexical(t) for t in x])
def encode(texts,model_dir,manifest):
 import onnxruntime as ort
 from tokenizers import Tokenizer
 md=Path(model_dir)
 for r in manifest['artifacts']:
  p=md/r['path']
  if p.stat().st_size!=r['size_bytes'] or file_hash(p)!=r['sha256']:raise SystemExit('encoder artifact hash mismatch')
 o=ort.SessionOptions();o.intra_op_num_threads=1;o.inter_op_num_threads=1;o.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL;sess=ort.InferenceSession(str(md/'onnx/model_quint8_avx2.onnx'),sess_options=o,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(md/'tokenizer.json'));tok.enable_truncation(max_length=128);names={x.name:x.type for x in sess.get_inputs()};on=sess.get_outputs()[0].name;out=[]
 for j in range(0,len(texts),32):
  ee=tok.encode_batch(texts[j:j+32]);n=max(len(z.ids) for z in ee);ids=np.zeros((len(ee),n),np.int64);att=np.zeros_like(ids);types=np.zeros_like(ids)
  for i,z in enumerate(ee):ids[i,:len(z.ids)]=z.ids;att[i,:len(z.ids)]=z.attention_mask;types[i,:len(z.ids)]=z.type_ids
  feed={}
  for k,v in [('input_ids',ids),('attention_mask',att),('token_type_ids',types)]:
   if k in names:feed[k]=v if 'int64' in names[k] else v.astype(np.int32)
  z=sess.run([on],feed)[0]
  if z.ndim==3:
   m=att[:,:,None].astype(z.dtype);z=(z*m).sum(1)/np.maximum(m.sum(1),1e-9)
  z=z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12);out.append(z.astype(np.float32))
 return np.concatenate(out)
def f1(y,p):
 tp=np.sum((y==1)&(p==1));fp=np.sum((y==0)&(p==1));fn=np.sum((y==1)&(p==0));return float(2*tp/max(2*tp+fp+fn,1))
def cluster_boot(y,a,b,g):
 gs=sorted(set(g.tolist()));ix={x:i for i,x in enumerate(gs)};rowix=np.array([ix[x] for x in g]);cm=np.zeros((len(gs),6),np.int64)
 for i in range(len(gs)):
  use=rowix==i;yy=y[use]
  for j,p in enumerate([a,b]):
   q=p[use];cm[i,3*j:3*j+3]=[np.sum((yy==1)&(q==1)),np.sum((yy==0)&(q==1)),np.sum((yy==1)&(q==0))]
 rng=np.random.Generator(np.random.PCG64(SEED));d=np.empty(B)
 for i in range(B):
  c=cm[rng.integers(0,len(gs),len(gs))].sum(0);fa=2*c[0]/max(2*c[0]+c[1]+c[2],1);fb=2*c[3]/max(2*c[3]+c[4]+c[5],1);d[i]=fb-fa
 return float(f1(y,b)-f1(y,a)),[float(x) for x in np.quantile(d,[.025,.975])],len(gs),d

def main():
 p=argparse.ArgumentParser();p.add_argument('--test',required=True);p.add_argument('--train',required=True);p.add_argument('--dev',required=True);p.add_argument('--model-dir',required=True);p.add_argument('--result-dir',required=True);p.add_argument('--archive',required=True);p.add_argument('--out',required=True);a=p.parse_args();threadpool_limits(1)
 sm=json.loads(SOURCE.read_text());mm=json.loads(MODEL.read_text());archive=json.loads(Path(a.archive).read_text());trainfit=json.loads((Path(a.result_dir)/'train_result.json').read_text());modelpath=Path(a.result_dir)/'models.npz'
 if file_hash(SOURCE)!=archive['source']['source_manifest_sha256'] or file_hash(MODEL)!=archive['source']['model_manifest_sha256'] or file_hash(modelpath)!=archive['source']['models_sha256'] or file_hash(Path(a.result_dir)/'train_result.json')!=archive['source']['train_result_sha256']:raise SystemExit('manifest/model archive hash mismatch')
 if trainfit['status']!='TRAIN_ONLY_H1_FIT_COMPLETE_TEST_NOT_RUN':raise SystemExit('test scope differs from frozen train fit')
 train,train_src=source_rows(a.train,'train',sm);devrows,dev_src=source_rows(a.dev,'dev',sm);test,test_src=source_rows(a.test,'test',sm);order=sorted({r['type'] for row in train for r in row['relations']})
 gt={group(row['tokens']) for row in train};gd={group(row['tokens']) for row in devrows};txt,y,g,ids=pairs(test,order)
 if ids!=[q['source_pair'] for q in archive['predictions']] or set(g.tolist())&set(gt.tolist()) or set(g.tolist())&set(gd.tolist()) or len(set(g.tolist()))!=len(test):raise SystemExit('pair identity or split group audit failed')
 model=np.load(modelpath);X=lexical_matrix(txt);E=encode(txt,a.model_dir,mm);H=np.where(E@model['projection']>=0,1,-1).astype(np.int8);th=model['thresholds'];predA=(X.astype(np.float32)@model['proto_A'].T/np.sqrt(DIM)>=th[0]).astype(np.uint8);predB=(H.astype(np.float32)@model['proto_B'].T/np.sqrt(DIM)>=th[1]).astype(np.uint8)
 mean,ci,ncluster,draws=cluster_boot(y,predA,predB,g);saved=archive['H1_B_minus_A'];
 if mean!=saved['mean_difference'] or ci!=saved['ci95'] or ncluster!=saved['clusters'] or draws.tolist()!=saved['bootstrap_differences']:raise SystemExit('bootstrap result mismatch')
 if not np.array_equal(y,np.asarray([r['gold'] for r in archive['predictions']],np.uint8)) or not np.array_equal(predA,np.asarray([r['A'] for r in archive['predictions']],np.uint8)) or not np.array_equal(predB,np.asarray([r['B'] for r in archive['predictions']],np.uint8)):raise SystemExit('test prediction mismatch')
 stat='H1_PASS_PUBLIC_TEST' if ci[0]>0 else ('H1_FAIL_PUBLIC_TEST' if ci[1]<0 else 'H1_UNCERTAIN_PUBLIC_TEST')
 if stat!=archive['status']:raise SystemExit('decision mismatch')
 out={'audit':'PASS_R32_INDEPENDENT_H1_TEST_REPLAY','test_source':test_src,'train_source':train_src,'dev_source':dev_src,'test_rows':len(test),'test_pairs':len(y),'groups':ncluster,'all_H1_predictions_match':True,'bootstrap_draws_match':True,'decision':stat,'H2_H3_test_not_run':True,'test_verifier_sha256':file_hash(Path(__file__))}
 Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
