#!/usr/bin/env python3
"""Independent corrected R32 H1 train-fit replay; no dev/test access."""
from __future__ import annotations
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
from sklearn.model_selection import GroupKFold
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[1];MAN=ROOT/'experiments/r32_fire/source_manifest.json';MM=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json';D=2048

def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):return sha(Path(p).read_bytes())
def git_blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def check_train(p,m):
 b=Path(p).read_bytes();actual={'bytes':len(b),'git_blob_sha1':git_blob(b),'sha256':sha(b)};expected={'bytes':m['train_bytes'],'git_blob_sha1':m['train_git_blob_sha1'],'sha256':m['train_sha256']}
 if actual!=expected:raise SystemExit('train payload mismatch before parse')
 rows=json.loads(b)
 if len(rows)!=m['expected_train_rows']:raise SystemExit('train row count mismatch')
 return rows,actual
def group_hash(tokens):return sha(' '.join(' '.join(str(v) for v in tokens).lower().split()).encode())
def mark(tokens,h,t):
 before={};after={}
 for role,e in [('HEAD',h),('TAIL',t)]:
  before.setdefault(int(e['start']),[]).append((0 if role=='HEAD' else 1,f'__{role}_{e["type"]}_START__'))
  after.setdefault(int(e['end']),[]).append((0 if role=='TAIL' else 1,f'__{role}_END__'))
 out=[]
 for i in range(len(tokens)+1):
  out.extend(s for _,s in sorted(before.get(i,[])))
  if i<len(tokens):out.append(str(tokens[i]))
  out.extend(s for _,s in sorted(after.get(i+1,[])))
 return ' '.join(out)
def construct(rows,order):
 labels={k:i for i,k in enumerate(order)};texts=[];targets=[];groups=[];pairids=[]
 for ri,row in enumerate(rows):
  ent=row['entities'];g=group_hash(row['tokens']);rels={}
  for rel in row['relations']:
   h=rel['head'];t=rel['tail'];k=rel['type']
   if not isinstance(h,int) or not isinstance(t,int) or h<0 or t<0 or h>=len(ent) or t>=len(ent) or k not in labels:raise SystemExit('invalid train relation reference')
   rels.setdefault((h,t),set()).add(labels[k])
  for h,eh in enumerate(ent):
   for t,et in enumerate(ent):
    yy=np.zeros(len(order),np.uint8)
    for c in rels.get((h,t),()):yy[c]=1
    texts.append(mark(row['tokens'],eh,et));targets.append(yy);groups.append(g);pairids.append([ri,h,t])
 return texts,np.stack(targets),np.asarray(groups),pairids
def lexical(text):
 words=text.lower().split();v=np.zeros(D,np.int16);fs=[]
 for n in range(1,4):
  for i in range(max(0,len(words)-n+1)):fs.append('w'+str(n)+':'+' '.join(words[i:i+n]))
 s=' '.join(words)
 for n in range(2,5):
  for i in range(max(0,len(s)-n+1)):fs.append('c'+str(n)+':'+s[i:i+n])
 for f in fs:
  b=hashlib.blake2b(f.encode(),digest_size=16).digest();j=int.from_bytes(b[:8],'little')%D;v[j]+=1 if b[8]&1 else -1
 return np.where(v>=0,1,-1).astype(np.int8)
def lexical_matrix(texts):return np.stack([lexical(x) for x in texts])
def make_projection():
 rng=np.random.Generator(np.random.PCG64(22061206));return rng.standard_normal((384,D),dtype=np.float32)/np.sqrt(D)
def contextual_hv(emb,p):return np.where(emb@p>=0,1,-1).astype(np.int8)
def prototypes(x,y):
 q=np.asarray(y,np.float32).T@x.astype(np.float32);return q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12)
def scores(x,p):return x.astype(np.float32)@p.T/np.sqrt(D)
def micro(y,p):
 tp=np.sum((y==1)&(p==1));fp=np.sum((y==0)&(p==1));fn=np.sum((y==1)&(p==0));return float(2*tp/max(2*tp+fp+fn,1))
def threshold(sc,y):
 best=(-1.,None)
 for th in np.linspace(-.25,.5,151):
  f=micro(y,(sc>=th).astype(np.uint8));cand=(f,float(th))
  if cand>best:best=cand
 return best[1]
def cv_hdc(x,y,g):
 out=np.zeros(y.shape,np.float32)
 for tr,va in GroupKFold(5).split(x,y,g):out[va]=scores(x[va],prototypes(x[tr],y[tr]))
 return threshold(out,y),out
def embed(texts,model_dir,manifest):
 import onnxruntime as ort
 from tokenizers import Tokenizer
 md=Path(model_dir)
 for item in manifest['artifacts']:
  f=md/item['path']
  if f.stat().st_size!=item['size_bytes'] or file_sha(f)!=item['sha256']:raise SystemExit('pinned model asset mismatch')
 op=ort.SessionOptions();op.intra_op_num_threads=1;op.inter_op_num_threads=1;op.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 sess=ort.InferenceSession(str(md/'onnx/model_quint8_avx2.onnx'),sess_options=op,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(md/'tokenizer.json'));tok.enable_truncation(max_length=128);names={q.name:q.type for q in sess.get_inputs()};on=sess.get_outputs()[0].name;vec=[]
 for pos in range(0,len(texts),32):
  enc=tok.encode_batch(texts[pos:pos+32]);length=max(len(x.ids) for x in enc);ids=np.zeros((len(enc),length),np.int64);att=np.zeros_like(ids);typ=np.zeros_like(ids)
  for i,e in enumerate(enc):ids[i,:len(e.ids)]=e.ids;att[i,:len(e.ids)]=e.attention_mask;typ[i,:len(e.ids)]=e.type_ids
  feed={}
  for name,val in [('input_ids',ids),('attention_mask',att),('token_type_ids',typ)]:
   if name in names:feed[name]=val if 'int64' in names[name] else val.astype(np.int32)
  z=sess.run([on],feed)[0]
  if z.ndim==3:
   mask=att[:,:,None].astype(z.dtype);z=(z*mask).sum(1)/np.maximum(mask.sum(1),1e-9)
  if z.shape[1]!=384:raise SystemExit('MiniLM output width mismatch')
  z=z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12);vec.append(z.astype(np.float32))
 return np.concatenate(vec)
def main():
 a=argparse.ArgumentParser();a.add_argument('--train',required=True);a.add_argument('--model-dir',required=True);a.add_argument('--result-dir',required=True);a.add_argument('--out',required=True);args=a.parse_args();threadpool_limits(1);start=time.perf_counter()
 sm=json.loads(MAN.read_text());mm=json.loads(MM.read_text());rdir=Path(args.result_dir);res=json.loads((rdir/'train_result.json').read_text());modpath=rdir/'models.npz';mods=np.load(modpath)
 if res['source_manifest_sha256']!=file_sha(MAN) or res['model_manifest_sha256']!=file_sha(MM) or res['models_sha256']!=file_sha(modpath):raise SystemExit('frozen manifest/model hash mismatch')
 rows,src=check_train(args.train,sm);order=sorted({r['type'] for row in rows for r in row['relations']});texts,y,g,ids=construct(rows,order)
 if src!=res['source'] or order!=res['relation_label_order'] or ids!=res['train_pair_ids'] or g.tolist()!=res['train_group_fingerprints']:raise SystemExit('source pair/target/group reconstruction mismatch')
 X=lexical_matrix(texts);emb=embed(texts,args.model_dir,mm);P=mods['projection'];H=contextual_hv(emb,P)
 pa=prototypes(X,y);pb=prototypes(H,y)
 if not np.allclose(pa,mods['proto_A'],atol=1e-6) or not np.allclose(pb,mods['proto_B'],atol=1e-6):raise SystemExit('full train prototype mismatch')
 ta,ca=cv_hdc(X,y,g);tb,cb=cv_hdc(H,y,g)
 if not np.allclose(ca,mods['train_cv_scores_A'],atol=1e-6) or not np.allclose(cb,mods['train_cv_scores_B'],atol=1e-6):raise SystemExit('sentence-grouped OOF score mismatch')
 if not np.allclose([ta,tb],mods['thresholds'],atol=0,rtol=0):raise SystemExit('train OOF threshold mismatch')
 oofa=(ca>=ta).astype(np.uint8);oofb=(cb>=tb).astype(np.uint8)
 if not np.array_equal(oofa,mods['oof_pred_A']) or not np.array_equal(oofb,mods['oof_pred_B']):raise SystemExit('OOF prediction mismatch')
 if abs(micro(y,oofa)-res['oof_metrics']['A_lexical_hdc']['micro_f1'])>1e-12 or abs(micro(y,oofb)-res['oof_metrics']['B_minilm_hdc']['micro_f1'])>1e-12:raise SystemExit('OOF metrics mismatch')
 out={'audit':'PASS_R32_INDEPENDENT_CORRECTED_TRAIN_H1_REPLAY','source':src,'rows':len(rows),'pairs':len(y),'sentence_groups':len(set(g.tolist())),'pair_ids_and_targets_match':True,'A_B_prototypes_match':True,'A_B_OOF_scores_thresholds_predictions_match':True,'OOF_metrics_match':True,'dev_opened_by_verifier':False,'test_opened':False,'elapsed_s':time.perf_counter()-start,'verifier_sha256':file_sha(Path(__file__))}
 Path(args.out).parent.mkdir(parents=True,exist_ok=True);Path(args.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
