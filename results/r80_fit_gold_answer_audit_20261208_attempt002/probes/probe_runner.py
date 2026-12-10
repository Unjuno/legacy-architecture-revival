#!/usr/bin/env python3
"""Post-hoc fit-only counterfactual probe for CHILD child2 identifier mismatch."""
from __future__ import annotations
import argparse,hashlib,json,urllib.request,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_fit_ast_roundtrip_v2 import solve
COMMIT='2d5197b867452da937ab9cd44091ec962da8a0b4'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--train-jsonl',type=Path,default=ROOT/'results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl');ap.add_argument('--data-manifest',type=Path,default=ROOT/'results/r80_quite_h1_schema_archive_20261206_r2/data_manifest.json');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 meta=json.loads(a.data_manifest.read_text()); expected=meta['source_file_sha256']['child2.json']
 url=f'https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus/data/child2.json'
 raw=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'lav-fit-alignment-probe'}),timeout=60).read()
 if sha(raw)!=expected:raise ValueError('pinned CHILD child2 JSON hash mismatch')
 data=json.loads(raw); rows=[json.loads(x) for x in a.train_jsonl.read_text().splitlines() if x]
 prem='\n'.join(r['target'] for r in rows if r['group']=='CHILD' and r['subnetwork']=='child2' and r['kind']=='premise')
 out=[]
 for r in rows:
  if r['group']!='CHILD' or r['subnetwork']!='child2' or r['kind']!='qe':continue
  gold=float(data['evidence_query_pairs'][r['record_index']]['answer'])
  raw_result=solve(prem+'\n'+r['target'])
  counterfactual=solve(prem+'\n'+r['target'].replace('(person,','(child,'))
  if gold<0: match=counterfactual['status']=='inconsistent_evidence'
  else: match=counterfactual['status']=='numeric' and abs(counterfactual['probability']-gold)<=1e-6
  out.append({'record_index':r['record_index'],'gold_answer':gold,'raw_status':raw_result['status'],'counterfactual_status':counterfactual['status'],'counterfactual_probability':counterfactual.get('probability'),'counterfactual_matches_source_answer_at_1e-6':match})
 report={'study':'Post-hoc CHILD child2 fit entity alignment probe','status':'EXPLORATORY_COUNTERFACTUAL_ONLY','source_commit':COMMIT,'source_json_sha256':sha(raw),'subnetwork_premise_targets_contain_person':any('person' in r['target'] for r in rows if r['group']=='CHILD' and r['subnetwork']=='child2' and r['kind']=='premise'),'subnetwork_premise_targets_contain_child':sum('child' in r['target'] for r in rows if r['group']=='CHILD' and r['subnetwork']=='child2' and r['kind']=='premise'),'qe_count':len(out),'raw_inconsistent_count':sum(x['raw_status']=='inconsistent_evidence' for x in out),'counterfactual_matches':sum(x['counterfactual_matches_source_answer_at_1e-6'] for x in out),'rows':out,'interpretation_limit':'The person-to-child substitution was selected after seeing the mismatch; it diagnoses a plausible identifier alignment defect but is not confirmatory evidence or proof of why the official labels were produced.'}
 a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:report[k] for k in ('status','qe_count','raw_inconsistent_count','counterfactual_matches')},sort_keys=True))
if __name__=='__main__':main()
