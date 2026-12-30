#!/usr/bin/env python3
"""Create R75 v8 r10 by correcting the r9 L020-D surface-order metadata only."""
from __future__ import annotations
import argparse,copy,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'experiments/faustus_r75/template_registry_candidate_v8_r9.json'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);a=ap.parse_args()
 out=a.output if a.output.is_absolute() else ROOT/a.output
 if out.exists():raise FileExistsError(f'refusing to overwrite {out}')
 src_bytes=SOURCE.read_bytes();src=json.loads(src_bytes);candidate=copy.deepcopy(src)
 matches=[item for ln in candidate['lineages'] for item in ln['templates'].values() if item.get('template_id')=='R75V8-L020-D']
 if len(matches)!=1:raise ValueError('expected exactly one L020-D')
 item=matches[0]
 if item.get('text')!='In the taxonomy, narrower class {a} is a descendant of general class {b}.':raise ValueError('unexpected r9 wording')
 if item.get('surface_argument_order')!=['b','a']:raise ValueError('unexpected r9 surface order')
 if item.get('review',{}).get('decision')!='PENDING' or item.get('trigger_review',{}).get('reviewer_role')!='PENDING_INDEPENDENT_HUMAN_REVIEW':raise ValueError('r9 is not an unreviewed draft')
 item['surface_argument_order']=['a','b']
 candidate['parent_registry_path']='experiments/faustus_r75/template_registry_candidate_v8_r9.json'
 candidate['parent_registry_sha256']=hashlib.sha256(src_bytes).hexdigest()
 candidate['builder_sha256']=sha(__file__)
 candidate['decision_note']='v8 r10 is an additive metadata-only successor to r9: it corrects the placeholder surface_argument_order for L020-D to match the unchanged sentence. All form semantics, trigger review, overlaps and generation remain unreviewed/closed.'
 out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(candidate,indent=2,ensure_ascii=False)+'\n')
 reloaded=json.loads(out.read_text())
 if reloaded['lineages'][19]['templates']['D']['surface_argument_order']!=['a','b']:
  out.unlink();raise RuntimeError('surface-order metadata did not round-trip')
 print(json.dumps({'status':'DRAFT_REVIEW_CANDIDATE_PREPARED_NOT_FROZEN','output':str(out.relative_to(ROOT)),'candidate_sha256':sha(out),'parent_sha256':hashlib.sha256(src_bytes).hexdigest(),'changed_form':'R75V8-L020-D','changed_field':'surface_argument_order','new_value':['a','b'],'task_rows_generated':0,'all_reviews_pending':True},indent=2,sort_keys=True))
if __name__=='__main__':main()
