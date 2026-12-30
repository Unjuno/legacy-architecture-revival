#!/usr/bin/env python3
"""Independent R61 H1 confirmation replay, including teacher feature extraction."""
import argparse,hashlib,json,os,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import joblib,numpy as np
ROOT=Path(__file__).resolve().parents[1];REL=('parent_of','part_of','located_in','works_for');SEEDS=(17,23,41)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(z) for z in Path(p).read_text().splitlines() if z.strip()]
def answers(stories,labels):
 out=[]
 for s,labs in zip(stories,labels):
  for q in s['queries']:
   cur={q['start']}
   for r in q['relations']:cur={f['tail'] for f in s['facts'] if labs.get(f['fact_id'])==r and f['head'] in cur}
   out.append((s['story_id'],q['query_id'],int(q['answer']),int(q['target'] in cur)))
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data-dir',type=Path,required=True);ap.add_argument('--model-dir',type=Path,required=True);ap.add_argument('--teacher-run',type=Path,required=True);ap.add_argument('--run',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 stories=read(a.data_dir/'confirmation.jsonl');facts=[f for s in stories for f in s['facts']];sys.path.insert(0,str(ROOT/'experiments/r61_faustus_transfer'));import h2_dev;emb,_,_,_,_=h2_dev.embed([f['text'] for f in facts],a.model_dir);templates=json.loads((ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json').read_text())['templates'];expected=[]
 for seed in SEEDS:
  pred=joblib.load(a.teacher_run/f'seed_{seed}'/'teacher.joblib').predict(emb);cur=0;maps=[]
  for s in stories:
   d={}
   for f in s['facts']:d[f['fact_id']]=REL[int(pred[cur])];cur+=1
   maps.append(d)
  expected.extend((seed,'B',*r) for r in answers(stories,maps))
 for method,idx in [('A',8),('O',None)]:
  labs=[]
  for s in stories:
   d={}
   for f in s['facts']:
    hit=f['relation'] if idx is None else None
    if idx is not None:
     for rel in REL:
      if f['text']==templates[rel][idx].format(head=f['head'],tail=f['tail']):hit=rel
    d[f['fact_id']]=hit
   labs.append(d)
  expected.extend((0,method,*r) for r in answers(stories,labs))
 saved=[json.loads(z) for z in (a.run/'query_predictions.jsonl').read_text().splitlines() if z.strip()];key=lambda x:(x['seed'],x['method'],x['story_id'],x['query_id'],x['gold'],x['predicted']);want={(x[0],x[1],x[2],x[3],x[4],x[5]) for x in expected};got={key(x) for x in saved};mismatch=len(want^got)+int(len(saved)!=len(got));s=json.loads((a.run/'summary.json').read_text());valid=all(s.get(k)==v for k,v in [('scorer_sha256',sha(ROOT/'experiments/r61_faustus_transfer/h1_confirm.py')),('confirmation_sha256',sha(a.data_dir/'confirmation.jsonl')),('query_predictions_sha256',sha(a.run/'query_predictions.jsonl')),('fact_predictions_sha256',sha(a.run/'fact_predictions.jsonl'))]);acc={m:float(np.mean([z[4]==z[5] for z in expected if z[1]==m])) for m in ('B','A','O')};valid &= all(abs(acc[m]-float(s[key]))<1e-12 for m,key in [('B','teacher_answer_accuracy'),('A','exact_cue_answer_accuracy'),('O','oracle_answer_accuracy')]);out={'status':'PASS_R61_H1_CONFIRMATION_REPLAY' if mismatch==0 and valid else 'FAIL_R61_H1_CONFIRMATION_REPLAY','prediction_rows':len(saved),'replayed_rows':len(expected),'prediction_mismatches':mismatch,'replayed_accuracies':acc,'summary_hash_and_metric_checks_pass':bool(valid),'confirmation_accessed':True,'raw_text_saved':False}
 a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
