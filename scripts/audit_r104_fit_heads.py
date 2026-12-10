#!/usr/bin/env python3
"""Independently inspect serialized R104 fit heads and frozen settings; no predictions."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
import joblib
ROOT=Path(__file__).resolve().parents[1]
SEEDS=(17,29,43)
DIMS={'F':2751,'B_mean':384,'B_pair':1536}
REL={'assigned_to','contains','derived_from','precedes'}

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--profile-dir',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 profile_dir=a.profile_dir if a.profile_dir.is_absolute() else ROOT/a.profile_dir
 meta=json.loads((profile_dir/'fit_profile.json').read_text());errors=[];models=[]
 if meta.get('status')!='FIT_ONLY_HEADS_TRAINED_NO_EVALUATION':errors.append('profile_status_mismatch')
 if not meta.get('no_dev_or_confirmation_read') or not meta.get('no_predictions_or_metrics_written'):errors.append('scope_declaration_mismatch')
 for system,dim in DIMS.items():
  for seed in SEEDS:
   name=f'{system}_seed{seed}';path=profile_dir/(name+'.joblib')
   if not path.exists():errors.append(f'missing_artifact:{name}');continue
   heads=joblib.load(path)
   if set(heads)!={'relation','source_first'}:errors.append(f'head_keys:{name}')
   for key,expected_classes in [('relation',REL),('source_first',{False,True})]:
    model=heads.get(key)
    if model is None:continue
    if set(model.classes_.tolist())!=expected_classes:errors.append(f'class_set:{name}:{key}')
    if model.coef_.shape[1]!=dim:errors.append(f'feature_dimension:{name}:{key}')
    if model.C!=1.0 or model.max_iter!=2000 or model.solver!='lbfgs' or model.random_state!=seed:errors.append(f'logistic_settings:{name}:{key}')
    if max(model.n_iter_)>2000:errors.append(f'iteration_limit:{name}:{key}')
   models.append({'name':name,'sha256':sha(path),'bytes':path.stat().st_size})
 vectors=joblib.load(profile_dir/'sparse_vectorizers.joblib')
 for key in ('word','character'):
  if key not in vectors:errors.append(f'missing_vectorizer:{key}')
 if not errors:
  word,char=vectors['word'],vectors['character']
  if word.analyzer!='word' or word.ngram_range!=(1,2):errors.append('word_vectorizer_settings')
  if char.analyzer!='char' or char.ngram_range!=(2,5):errors.append('character_vectorizer_settings')
 report={'status':'PASS_FIT_HEAD_ARTIFACT_AUDIT' if not errors else 'FAIL_FIT_HEAD_ARTIFACT_AUDIT','errors':errors,'profile_sha256':sha(profile_dir/'fit_profile.json'),'head_count':len(models),'heads':models,'data_evaluated':False}
 output=a.output if a.output.is_absolute() else ROOT/a.output;output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
