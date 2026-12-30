#!/usr/bin/env python3
"""Post-hoc class/error breakdown of already viewed R25 training-split outputs."""
from __future__ import annotations
import argparse, hashlib, json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--model',type=Path,required=True);ap.add_argument('--cold',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 d=json.loads(a.data.read_text());r=json.loads(a.archive.read_text());m=json.loads(a.model.read_text());rels=m['relations']
 if sha(a.data)!=r['dataset_sha256']:raise SystemExit('dataset hash mismatch')
 ids=m['evaluation_ids'];cold=json.loads(a.cold.read_text());
 if ids!=r['evaluation_ids']:raise SystemExit('evaluation ID manifest mismatch')
 teacher_runs=[x for x in cold if x['kind']=='teacher'];serving=[x['predictions'] for x in teacher_runs]
 if len(teacher_runs)!=5 or any(x!=serving[0] for x in serving[1:]):raise SystemExit('cold teacher replicas differ')
 gold=[]
 for sid in ids:
  rel,ix=sid.rsplit(':',1); gold.append(rels.index(rel))
 gold=np.asarray(gold);pred={k:np.asarray(v) for k,v in r['predictions'].items()};pred['teacher_serving']=np.asarray(serving[0])
 if any(len(v)!=len(gold) for v in pred.values()):raise SystemExit('prediction/evaluation length mismatch')
 classes={}
 for j,rel in enumerate(rels):
  ix=np.flatnonzero(gold==j);classes[rel]={'n':int(len(ix)),**{k:{'correct':int(np.sum(v[ix]==gold[ix])),'accuracy':float(np.mean(v[ix]==gold[ix]))} for k,v in pred.items()}}
 teacher=pred['teacher_serving']==gold;teacher_mixed=pred['teacher']==gold;dist=pred['student_distilled']==gold;hard=pred['student_hard']==gold
 overlap={'serving_teacher_correct_distilled_wrong':int(np.sum(teacher&~dist)),'serving_teacher_wrong_distilled_correct':int(np.sum(~teacher&dist)),'mixed_batch_teacher_correct_distilled_wrong':int(np.sum(teacher_mixed&~dist)),'mixed_batch_teacher_wrong_distilled_correct':int(np.sum(~teacher_mixed&dist)),'serving_teacher_correct_hard_wrong':int(np.sum(teacher&~hard)),'serving_teacher_wrong_hard_correct':int(np.sum(~teacher&hard)),'distilled_wrong_hard_correct':int(np.sum(~dist&hard)),'distilled_correct_hard_wrong':int(np.sum(dist&~hard))}
 confusion={k:{rels[i]:dict(Counter(rels[int(v)] for v in pred[k][gold==i] if int(v)!=i)) for i in range(len(rels)) if any(pred[k][gold==i]!=i)} for k in pred}
 out={'status':'POST_HOC_HYPOTHESIS_GENERATING_ONLY_NO_MODEL_SELECTION','dataset_sha256':sha(a.data),'archive_sha256':sha(a.archive),'model_metadata_sha256':sha(a.model),'cold_benchmark_sha256':sha(a.cold),'evaluation_n':len(ids),'relation_count':len(rels),'teacher_context_prediction_mismatch_count':int(np.sum(pred['teacher']!=pred['teacher_serving'])),'class_metrics':classes,'paired_correctness_overlap':overlap,'off_diagonal_confusions':confusion,'aggregate_accuracy':{k:float(np.mean(v==gold)) for k,v in pred.items()},'interpretation':'Class/error summaries describe a previously viewed R25 held-out slice. The main runner teacher used mixed-context batches; teacher_serving uses the five identical cold evaluation-only batches (the actual registered serving path). This is post-hoc diagnosis only and does not alter R25 gates. Reserve fresh source IDs for any next run.'}
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'status':out['status'],'aggregate_accuracy':out['aggregate_accuracy'],'paired_correctness_overlap':overlap}))
if __name__=='__main__':main()
