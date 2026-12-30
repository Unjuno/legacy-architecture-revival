#!/usr/bin/env python3
"""Independent replay verifier for R61 MiniLM/sparse development outputs."""
import argparse,hashlib,json,os,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import joblib,numpy as np,onnxruntime as ort
from scipy.sparse import hstack
from scipy.special import logsumexp
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize
from tokenizers import Tokenizer
ROOT=Path(__file__).resolve().parents[1];LABELS=('parent_of','part_of','located_in','works_for');SEEDS=(17,23,41)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return [json.loads(z) for z in Path(p).read_text().splitlines() if z.strip()]
def encode(texts,model_dir):
 model=json.loads((ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json').read_text());
 for x in model['artifacts']:
  p=model_dir/x['path'];
  if p.stat().st_size!=x['size_bytes'] or digest(p)!=x['sha256']:raise ValueError('teacher artifact integrity')
 s=ort.SessionOptions();s.intra_op_num_threads=s.inter_op_num_threads=1;s.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 session=ort.InferenceSession(str(model_dir/'onnx/model_quint8_avx2.onnx'),sess_options=s,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(model_dir/'tokenizer.json'));tok.enable_truncation(max_length=128);input_types={i.name:i.type for i in session.get_inputs()};out=session.get_outputs()[0].name;vectors=[]
 for start in range(0,len(texts),32):
  es=tok.encode_batch(texts[start:start+32]);width=max(map(lambda z:len(z.ids),es));ii=np.zeros((len(es),width),np.int64);am=np.zeros_like(ii);ti=np.zeros_like(ii)
  for j,e in enumerate(es):ii[j,:len(e.ids)]=e.ids;am[j,:len(e.ids)]=e.attention_mask;ti[j,:len(e.ids)]=e.type_ids
  feed={}
  for k,v in [('input_ids',ii),('attention_mask',am),('token_type_ids',ti)]:
   if k in input_types:feed[k]=v if 'int64' in input_types[k] else v.astype(np.int32)
  z=session.run([out],feed)[0]
  if z.ndim==3:
   mask=am[:,:,None].astype(z.dtype);z=(z*mask).sum(1)/np.maximum(mask.sum(1),1e-9)
  vectors.append((z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12)).astype(np.float32))
 return np.concatenate(vectors)
def features(texts):
 w=HashingVectorizer(analyzer='word',ngram_range=(1,2),n_features=2**17,alternate_sign=False,norm='l2',lowercase=True,token_pattern=r'(?u)\b\w+\b')
 c=HashingVectorizer(analyzer='char',ngram_range=(3,5),n_features=2**17,alternate_sign=False,norm='l2',lowercase=True,token_pattern=None)
 return normalize(hstack((w.transform(texts),c.transform(texts)),format='csr'),norm='l2',copy=False)
def answer(stories,predictions):
 out=[]
 for s,lab in zip(stories,predictions):
  for q in s['queries']:
   active={q['start']}
   for relation in q['relations']:
    active={f['tail'] for f in s['facts'] if f['relation']==relation and f['head'] in active}
   out.append((s['story_id'],q['query_id'],int(q['answer']),int(q['target'] in active)))
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--model-dir',type=Path,required=True);ap.add_argument('--run',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 train,dev=load(a.data_dir/'train.jsonl'),load(a.data_dir/'development.jsonl');ft=[f for s in train for f in s['facts']];fd=[f for s in dev for f in s['facts']];texts=[f['text'] for f in ft+fd];n=len(ft);emb=encode(texts,a.model_dir);X=features(texts);actual=[];fact_actual=[];summary=json.loads((a.run/'summary.json').read_text())
 for seed in SEEDS:
  d=a.run/f'seed_{seed}';teacher=joblib.load(d/'teacher.joblib');direct=joblib.load(d/'direct_sparse.joblib');Wdata=np.load(d/'student_softmax.npz');W=Wdata['W'];b=Wdata['b']
  ps={'B':teacher.predict(emb[n:]),'C':np.asarray(X[n:]@W+b).argmax(1),'E':direct.predict(X[n:])};idx=0;P={m:[] for m in ps}
  goldfacts=[LABELS.index(f['relation']) for f in fd]
  for i,f in enumerate(fd):fact_actual.append((seed,f['fact_id'],goldfacts[i],int(ps['B'][i]),int(ps['C'][i]),int(ps['E'][i])))
  for story in dev:
   labels={m:{} for m in ps}
   for f in story['facts']:
    for method,preds in ps.items():labels[method][f['fact_id']]=LABELS[int(preds[idx])]
    idx+=1
   for method in ps:P[method].append(labels[method])
  # idx resets to the dev suffix for each seed
  idx=n
  for method in ps:
   rows=answer(dev,P[method]);actual.extend((seed,method,*r) for r in rows)
 # normalized archived records contain only IDs, labels, and predictions
 saved=[json.loads(z) for z in (a.run/'predictions.jsonl').read_text().splitlines() if z.strip()]
 observed={(x['seed'],x['method'],x['story_id'],x['query_id'],x['gold'],x['predicted']) for x in saved};expected=set(actual)
 mismatches=len(observed^expected)
 if len(observed)!=len(saved):mismatches+=1
 savedfacts=[json.loads(z) for z in (a.run/'fact_predictions.jsonl').read_text().splitlines() if z.strip()]
 factkey=lambda z:(z['seed'],z['fact_id'],z['gold'],z['B'],z['C'],z['E'])
 fact_mismatches=len({factkey(z) for z in savedfacts}^set(fact_actual))+int(len(savedfacts)!=len({factkey(z) for z in savedfacts}))
 summary_ok=bool(summary.get('registered_commit') and summary.get('mean_teacher_answer_accuracy') is not None and summary.get('runner_sha256')==digest(ROOT/'experiments/r61_faustus_transfer/h2_dev.py') and summary.get('verifier_sha256')==digest(Path(__file__).resolve()) and summary.get('generator_sha256')==digest(ROOT/'experiments/r61_faustus_transfer/generate_data.py') and summary.get('template_manifest_sha256')==digest(ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json'))
 accuracy_checks=[]
 for seed in SEEDS:
  sr=next(z for z in summary['seed_results'] if z['seed']==seed)
  for method,keyname in [('B','teacher_dev_answer_accuracy'),('C','student_dev_answer_accuracy'),('E','direct_sparse_dev_answer_accuracy')]:
   rr=[z for z in actual if z[0]==seed and z[1]==method];acc=sum(z[4]==z[5] for z in rr)/len(rr)
   accuracy_checks.append(abs(acc-float(sr[keyname]))<1e-12)
  tmpl=json.loads((ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json').read_text())['templates']; ac=[]
  for st in dev:
   labs={}
   for f in st['facts']:
    hit=None
    for rel in LABELS:
     if f['text']==tmpl[rel][6].format(head=f['head'],tail=f['tail']):hit=rel
    labs[f['fact_id']]=hit
   for q in st['queries']:
    active={q['start']}
    for rel in q['relations']:active={f['tail'] for f in st['facts'] if labs[f['fact_id']]==rel and f['head'] in active}
    ac.append(int(q['answer'])==int(q['target'] in active))
  accuracy_checks.append(abs(float(np.mean(ac))-float(sr['exact_cue_dev_answer_accuracy']))<1e-12)
  art={p.name:digest(p) for p in (a.run/f'seed_{seed}').iterdir()}
  accuracy_checks.append(art==summary.get('model_artifact_sha256',{}).get(str(seed)))
 mean_b=np.mean([z['teacher_dev_answer_accuracy'] for z in summary['seed_results']]);mean_c=np.mean([z['student_dev_answer_accuracy'] for z in summary['seed_results']]);gate_h1=bool(mean_b>=.95);gate_h2=bool(mean_b>=.95 and mean_c>=mean_b-.02 and all(z['student_softmax_fit']['success'] for z in summary['seed_results']))
 summary_ok=summary_ok and all(accuracy_checks) and summary.get('dev_h1_gate')==gate_h1 and summary.get('dev_h2_gate')==gate_h2 and summary.get('prediction_sha256')==digest(a.run/'predictions.jsonl') and summary.get('fact_prediction_sha256')==digest(a.run/'fact_predictions.jsonl')
 report={'status':'PASS_R61_H2_INDEPENDENT_REPLAY' if mismatches==0 and fact_mismatches==0 and summary_ok else 'FAIL_R61_H2_INDEPENDENT_REPLAY','prediction_rows':len(saved),'replayed_rows':len(actual),'prediction_mismatches':mismatches,'fact_prediction_rows':len(savedfacts),'fact_prediction_mismatches':fact_mismatches,'model_artifact_hashes':{str(s):{p.name:digest(p) for p in (a.run/f'seed_{s}').iterdir()} for s in SEEDS},'teacher_artifacts_verified':True,'summary_present':summary_ok,'confirmation_accessed':False,'raw_text_saved':False,'python':sys.version.split()[0]}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
