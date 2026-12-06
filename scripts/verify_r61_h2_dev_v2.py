#!/usr/bin/env python3
"""Corrected independent replay for R61 H2 using a pinned feature cache.

This v2 explicitly consumes each method's predicted fact labels in the path
executor; the first verifier accidentally substituted gold relation labels.
The feature cache is integrity-pinned to the runner's source/model manifests.
"""
import argparse,hashlib,json,os,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import joblib,numpy as np
from scipy.sparse import load_npz
ROOT=Path(__file__).resolve().parents[1];LABELS=('parent_of','part_of','located_in','works_for');SEEDS=(17,23,41)
OLD_VERIFIER_SHA='5ecb4c3497c58eb8b1cfe075667e5d1b9b997d80a17f37eb376555c3b2ba13ec'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return [json.loads(z) for z in Path(p).read_text().splitlines() if z.strip()]
def answer(stories,predictions):
 out=[]
 for s,lab in zip(stories,predictions):
  for q in s['queries']:
   active={q['start']}
   for relation in q['relations']:
    active={f['tail'] for f in s['facts'] if lab.get(f['fact_id'])==relation and f['head'] in active}
   out.append((s['story_id'],q['query_id'],int(q['answer']),int(q['target'] in active)))
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--run',type=Path,required=True);ap.add_argument('--feature-cache',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 train,dev=load(a.data_dir/'train.jsonl'),load(a.data_dir/'development.jsonl');ft=[f for s in train for f in s['facts']];fd=[f for s in dev for f in s['facts']];n=len(ft);summary=json.loads((a.run/'summary.json').read_text());cm=json.loads((a.feature_cache/'metadata.json').read_text())
 if summary.get('verifier_sha256')!=OLD_VERIFIER_SHA:raise SystemExit('UNEXPECTED_ORIGINAL_VERIFIER_HASH')
 if digest(a.feature_cache/'embeddings.npy')!=summary.get('feature_cache_embeddings_sha256') or digest(a.feature_cache/'sparse_features.npz')!=summary.get('feature_cache_sparse_sha256') or digest(a.feature_cache/'metadata.json')!=summary.get('feature_cache_metadata_sha256'):raise SystemExit('FEATURE_CACHE_HASH_MISMATCH')
 if cm.get('train_sha256')!=digest(a.data_dir/'train.jsonl') or cm.get('development_sha256')!=digest(a.data_dir/'development.jsonl'):raise SystemExit('FEATURE_CACHE_SOURCE_DATA_MISMATCH')
 emb=np.load(a.feature_cache/'embeddings.npy',mmap_mode='r');X=load_npz(a.feature_cache/'sparse_features.npz');actual=[];facts=[];summary_ok=bool(summary.get('runner_sha256')==digest(ROOT/'experiments/r61_faustus_transfer/h2_dev.py') and summary.get('generator_sha256')==digest(ROOT/'experiments/r61_faustus_transfer/generate_data.py') and summary.get('template_manifest_sha256')==digest(ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json'))
 gold=[LABELS.index(f['relation']) for f in fd]
 expectedfacts=[]
 for seed in SEEDS:
  d=a.run/f'seed_{seed}';teacher=joblib.load(d/'teacher.joblib');direct=joblib.load(d/'direct_sparse.joblib');z=np.load(d/'student_softmax.npz');W=z['W'];b=z['b'];pred={'B':teacher.predict(emb[n:]),'C':np.asarray(X[n:]@W+b).argmax(1),'E':direct.predict(X[n:])};maps={m:[] for m in pred};cursor=0
  for story in dev:
   row={m:{} for m in pred}
   for f in story['facts']:
    i=cursor;cursor+=1
    for method,p in pred.items():row[method][f['fact_id']]=LABELS[int(p[i])]
   for method in pred:maps[method].append(row[method])
  cursor=0
  for method in pred:actual.extend((seed,method,*r) for r in answer(dev,maps[method]))
  sr=next(q for q in summary['seed_results'] if q['seed']==seed)
  for method,key in [('B','teacher_dev_answer_accuracy'),('C','student_dev_answer_accuracy'),('E','direct_sparse_dev_answer_accuracy')]:
   rr=[r for r in actual if r[0]==seed and r[1]==method];acc=sum(r[4]==r[5] for r in rr)/len(rr);summary_ok &= abs(acc-float(sr[key]))<1e-12
  artifacts={p.name:digest(p) for p in d.iterdir()};summary_ok &= artifacts==summary.get('model_artifact_sha256',{}).get(str(seed))
  expectedfacts.extend((seed,f['fact_id'],gold[i],int(pred['B'][i]),int(pred['C'][i]),int(pred['E'][i])) for i,f in enumerate(fd))
 saved=[json.loads(z) for z in (a.run/'predictions.jsonl').read_text().splitlines() if z.strip()];key=lambda q:(q['seed'],q['method'],q['story_id'],q['query_id'],q['gold'],q['predicted']);expected={(r[0],r[1],r[2],r[3],r[4],r[5]) for r in actual};observed={key(q) for q in saved};mismatches=len(expected^observed)+int(len(saved)!=len(observed))
 fsaved=[json.loads(z) for z in (a.run/'fact_predictions.jsonl').read_text().splitlines() if z.strip()];fkey=lambda q:(q['seed'],q['fact_id'],q['gold'],q['B'],q['C'],q['E']);expected_facts=set(expectedfacts);observed_facts={fkey(q) for q in fsaved};fm=len(expected_facts^observed_facts)+int(len(fsaved)!=len(observed_facts))
 summary_ok &= summary.get('prediction_sha256')==digest(a.run/'predictions.jsonl') and summary.get('fact_prediction_sha256')==digest(a.run/'fact_predictions.jsonl')
 report={'status':'PASS_R61_H2_INDEPENDENT_REPLAY' if mismatches==0 and fm==0 and summary_ok else 'FAIL_R61_H2_INDEPENDENT_REPLAY','verifier_version':'v2-prediction-path-corrected','prediction_rows':len(saved),'replayed_rows':len(actual),'prediction_mismatches':mismatches,'fact_prediction_rows':len(fsaved),'fact_prediction_mismatches':fm,'summary_matches_replay':bool(summary_ok),'feature_cache_hashes_verified':True,'feature_cache_embedding_recomputed':False,'old_verifier_bug_corrected':'predicted relation labels are now passed to the typed-path executor','confirmation_accessed':False,'python':sys.version.split()[0]}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
