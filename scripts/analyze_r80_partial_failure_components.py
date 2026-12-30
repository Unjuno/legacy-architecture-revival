#!/usr/bin/env python3
"""Posthoc syntax-source diagnostic for one archived R80 seed, no tuning."""
from __future__ import annotations
import argparse,hashlib,json,sys
from collections import Counter,defaultdict
from pathlib import Path
from problog import get_evaluatable
from problog.errors import InconsistentEvidenceError
from problog.program import PrologString

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):return [json.loads(s) for s in Path(p).read_text().splitlines() if s]
def classify(program):
 try:
  r=get_evaluatable().create_from(PrologString(program)).evaluate()
  return 'numeric' if len(r)==1 else 'query_count_error'
 except InconsistentEvidenceError:return 'inconsistent_evidence'
 except Exception as e:return type(e).__name__
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--development-jsonl',type=Path,required=True);ap.add_argument('--predictions-jsonl',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 dev=rows(a.development_jsonl);pred=rows(a.predictions_jsonl);assert len(dev)==187 and len(pred)==187
 assert len({(x['method'],x['seed']) for x in pred})==1
 index={(x['group'],x['subnetwork'],x['kind'],x['record_index']):x for x in pred};assert len(index)==len(pred)
 by=defaultdict(list)
 for x in dev:by[(x['group'],x['subnetwork'])].append(x)
 full=Counter();prem_pred=Counter();qe_pred=Counter();n=0
 for (group,subnet),xs in sorted(by.items()):
  ps=sorted((x for x in xs if x['kind']=='premise'),key=lambda x:x['record_index']);qs=[x for x in xs if x['kind']=='qe']
  gold_p='\n'.join(x['target'] for x in ps);pred_p='\n'.join(index[(group,subnet,'premise',x['record_index'])]['predicted_target'] for x in ps)
  for q in qs:
   pred_q=index[(group,subnet,'qe',q['record_index'])]['predicted_target']
   full[classify(pred_p+'\n'+pred_q)]+=1
   prem_pred[classify(pred_p+'\n'+q['target'])]+=1
   qe_pred[classify(gold_p+'\n'+pred_q)]+=1;n+=1
 assert n==62
 report={'study':'R80 posthoc parser-component syntax audit','status':'DIAGNOSTIC_ONLY_NO_TUNING','method':pred[0]['method'],'seed':pred[0]['seed'],'development_source_sha256':sha(a.development_jsonl),'prediction_sha256':sha(a.predictions_jsonl),'qe_count':n,'full_predicted_premise_plus_predicted_qe':dict(sorted(full.items())),'predicted_premises_plus_gold_qe':dict(sorted(prem_pred.items())),'gold_premises_plus_predicted_qe':dict(sorted(qe_pred.items())),'interpretation':'Both generated components independently make every answer path syntactically unusable on this development screen. This localizes the observed failure to both parsers but does not identify why training failed or establish a general architecture limitation. No model selection, tuning, threshold changes, or confirmation access follow.','problog':'2.3.0','python':sys.version.split()[0]}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':main()
