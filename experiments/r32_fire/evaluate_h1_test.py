#!/usr/bin/env python3
"""Single-use R32 H1 A/B public-test evaluator; no H2/H3 test outputs."""
from __future__ import annotations
import argparse,hashlib,json,platform,resource,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[2];SRC=ROOT/'experiments/r32_fire/source_manifest.json';MM=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json';D=2048;BOOT=10000;BOOTSEED=3202512
sys.path.insert(0,str(ROOT/'experiments/r32_fire'));import fit_dev as core
def fs(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def f1(y,p):
 tp=np.sum((y==1)&(p==1));fp=np.sum((y==0)&(p==1));fn=np.sum((y==1)&(p==0));return float(2*tp/max(2*tp+fp+fn,1))
def perrel(y,p,order):
 z={}
 for i,r in enumerate(order):
  a=y[:,i];b=p[:,i];tp=int(np.sum((a==1)&(b==1)));fp=int(np.sum((a==0)&(b==1)));fn=int(np.sum((a==1)&(b==0)));z[r]={'support':int(a.sum()),'predicted':int(b.sum()),'tp':tp,'fp':fp,'fn':fn,'f1':2*tp/max(2*tp+fp+fn,1)}
 return z
def bootstrap(y,a,b,groups):
 uniq=sorted(set(groups.tolist()));gi={g:i for i,g in enumerate(uniq)};ix=np.array([gi[g] for g in groups]);counts=np.zeros((len(uniq),6),np.int64)
 for j in range(len(uniq)):
  q=ix==j;yy=y[q]
  for k,p in enumerate([a,b]):
   pp=p[q];tp=np.sum((yy==1)&(pp==1));fp=np.sum((yy==0)&(pp==1));fn=np.sum((yy==1)&(pp==0));counts[j,k*3:k*3+3]=[tp,fp,fn]
 rng=np.random.Generator(np.random.PCG64(BOOTSEED));draws=np.empty(BOOT,np.float64)
 for i in range(BOOT):
  c=counts[rng.integers(0,len(uniq),len(uniq))].sum(0);fa=2*c[0]/max(2*c[0]+c[1]+c[2],1);fb=2*c[3]/max(2*c[3]+c[4]+c[5],1);draws[i]=fb-fa
 return {'method':'paired sentence-cluster percentile bootstrap','seed':BOOTSEED,'resamples':BOOT,'clusters':len(uniq),'mean_difference':f1(y,b)-f1(y,a),'ci95':[float(v) for v in np.quantile(draws,[.025,.975])],'bootstrap_differences':draws.tolist()}
def main(test,train,dev,model_dir,result_dir,out):
 start=time.perf_counter();threadpool_limits(1);sm=json.loads(SRC.read_text());mm=json.loads(MM.read_text());res=json.loads((Path(result_dir)/'dev_result.json').read_text());modelsp=Path(result_dir)/'models.npz'
 if res['source']['train']!={'bytes':sm['train_bytes'],'git_blob_sha1':sm['train_git_blob_sha1'],'sha256':sm['train_sha256']} or res['source']['dev']!={'bytes':sm['dev_bytes'],'git_blob_sha1':sm['dev_git_blob_sha1'],'sha256':sm['dev_sha256']}:raise SystemExit('train/dev source identity in frozen dev result differs from current manifest')
 if fs(MM)!=sm['sentence_encoder_manifest_sha256'] or fs(modelsp)!=res['models_sha256']:raise SystemExit('frozen model hash mismatch')
 if res['h2_teacher_dev_adequate'] or res['h3_primary_comparator']['adequate']:raise SystemExit('H1-only test boundary does not match dev gate record')
 for sp in ['train','dev','test']:
  if sp=='test' and sm['test_sha256'] is None:raise SystemExit('test checksum not pinned')
 rows={};srcs={}
 for sp,path in [('train',train),('dev',dev),('test',test)]:rows[sp],srcs[sp]=core.verify_payload(Path(path),sp,sm)
 order=sorted({r['type'] for row in rows['train'] for r in row['relations']})
 _,_,tg,_,_=core.build_split(rows['train'],order);_,_,dg,_,_=core.build_split(rows['dev'],order);texts,y,g,ids,_=core.build_split(rows['test'],order)
 if len(set(g.tolist()))!=len(rows['test']) or set(g.tolist())&set(tg.tolist()) or set(g.tolist())&set(dg.tolist()):raise SystemExit('train/dev/test sentence fingerprint overlap; evaluation aborted')
 models=np.load(modelsp);x=core.lexical_matrix(texts);emb,toks,encs=embed_h1(texts,model_dir,mm);hx=core.binarize(emb,models['projection']);th=models['thresholds'];sa=core.cosine_scores(x,models['proto_A']);sb=core.cosine_scores(hx,models['proto_B']);pa=(sa>=th[0]).astype(np.uint8);pb=(sb>=th[1]).astype(np.uint8)
 ci=bootstrap(y,pa,pb,g);lo,hi=ci['ci95'];status='H1_PASS_PUBLIC_TEST' if lo>0 else ('H1_FAIL_PUBLIC_TEST' if hi<0 else 'H1_UNCERTAIN_PUBLIC_TEST')
 pred=[{'source_pair':ids[i],'gold':y[i].astype(int).tolist(),'A':pa[i].astype(int).tolist(),'B':pb[i].astype(int).tolist()} for i in range(len(ids))]
 result={'study':'R32 H1 only one-time public-test comparison','status':status,'access_boundary':{'test_opened':True,'test_used_for':'H1 frozen A lexical HDC vs B MiniLM-feature HDC only','H2_test':'NOT_RUN_TEACHER_DEV_ADEQUACY_GATE','H3_test':'NOT_RUN_MLP_DEV_ADEQUACY_GATE'},'source':{'train':srcs['train'],'dev':srcs['dev'],'test':srcs['test'],'source_manifest_sha256':fs(SRC),'model_manifest_sha256':fs(MM),'models_sha256':fs(modelsp),'dev_result_sha256':fs(Path(result_dir)/'dev_result.json')},'test_rows':len(rows['test']),'test_pair_count':len(y),'test_sentence_groups':len(set(g.tolist())),'test_positive_targets':int(y.sum()),'train_dev_test_group_overlap':False,'A_lexical_hdc':{'micro_f1':f1(y,pa),'exact_set_accuracy':float(np.mean(np.all(y==pa,axis=1))),'per_relation':perrel(y,pa,order)},'B_minilm_hdc':{'micro_f1':f1(y,pb),'exact_set_accuracy':float(np.mean(np.all(y==pb,axis=1))),'per_relation':perrel(y,pb,order)},'H1_B_minus_A':ci,'decision':status,'timing':{'tokenization_s':toks,'encoder_s':encs,'batch_size':32,'ort_threads':1},'memory':{'peak_process_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},'environment':{'python':platform.python_version(),'numpy':np.__version__,'onnxruntime':__import__('onnxruntime').__version__,'tokenizers':__import__('tokenizers').__version__,'elapsed_s':time.perf_counter()-start},'predictions':pred,'test_runner_sha256':fs(Path(__file__))}
 Path(out).parent.mkdir(parents=True,exist_ok=True);Path(out).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({'status':status,'A':result['A_lexical_hdc']['micro_f1'],'B':result['B_minilm_hdc']['micro_f1'],'difference':ci['mean_difference'],'ci95':ci['ci95'],'test_rows':len(rows['test']),'test_pairs':len(y)}))
def embed_h1(texts,model_dir,manifest):
 import onnxruntime as ort
 from tokenizers import Tokenizer
 md=Path(model_dir)
 for rec in manifest['artifacts']:
  p=md/rec['path']
  if p.stat().st_size!=rec['size_bytes'] or fs(p)!=rec['sha256']:raise SystemExit('pinned encoder asset mismatch')
 op=ort.SessionOptions();op.intra_op_num_threads=1;op.inter_op_num_threads=1;op.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 sess=ort.InferenceSession(str(md/'onnx/model_quint8_avx2.onnx'),sess_options=op,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(md/'tokenizer.json'));emb,toks,encs=core_embed(texts,tok,sess);return emb,toks,encs
def core_embed(texts,tok,sess):
 tok.enable_truncation(max_length=128);names={x.name:x.type for x in sess.get_inputs()};on=sess.get_outputs()[0].name;allx=[];toks=0.;encs=0.
 for st in range(0,len(texts),32):
  z=time.perf_counter();es=tok.encode_batch(texts[st:st+32]);L=max(len(e.ids) for e in es);ids=np.zeros((len(es),L),np.int64);att=np.zeros_like(ids);typ=np.zeros_like(ids)
  for i,e in enumerate(es):ids[i,:len(e.ids)]=e.ids;att[i,:len(e.ids)]=e.attention_mask;typ[i,:len(e.ids)]=e.type_ids
  toks+=time.perf_counter()-z;feed={}
  for k,v in [('input_ids',ids),('attention_mask',att),('token_type_ids',typ)]:
   if k in names:feed[k]=v if 'int64' in names[k] else v.astype(np.int32)
  z=time.perf_counter();out=sess.run([on],feed)[0];encs+=time.perf_counter()-z
  if out.ndim==3:
   m=att[:,:,None].astype(out.dtype);out=(out*m).sum(1)/np.maximum(m.sum(1),1e-9)
  out=out/np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1e-12);allx.append(out.astype(np.float32))
 return np.concatenate(allx),toks,encs
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--test',required=True);p.add_argument('--train',required=True);p.add_argument('--dev',required=True);p.add_argument('--model-dir',required=True);p.add_argument('--result-dir',required=True);p.add_argument('--out',required=True);a=p.parse_args();main(a.test,a.train,a.dev,a.model_dir,a.result_dir,a.out)
