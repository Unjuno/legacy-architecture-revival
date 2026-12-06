#!/usr/bin/env python3
"""Preregistered train/development adequacy gates for R70 H2 and H3."""
import argparse,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--program-seed',type=int,required=True);p.add_argument('--metrics',required=True);p.add_argument('--extraction-audit',required=True);p.add_argument('--bootstrap-q128',required=True);p.add_argument('--bootstrap-q256',required=True);p.add_argument('--report',required=True);a=p.parse_args();m=json.loads(Path(a.metrics).read_text());x=json.loads(Path(a.extraction_audit).read_text());b128=json.loads(Path(a.bootstrap_q128).read_text());b256=json.loads(Path(a.bootstrap_q256).read_text());errors=[];shared_invalid=[];H2={};H3={};h2_fail=[];h3_fail=[]
 if m.get('study_id')!='R70' or m.get('split')!='development' or m.get('program_seed')!=a.program_seed: shared_invalid.append('metrics_identity')
 if x.get('study_id')!='R70' or x.get('program_seed')!=a.program_seed or x.get('status')!='PASS': shared_invalid.append('extraction_audit')
 for q,b in ((128,b128),(256,b256)):
  if b.get('status')!='PASS' or b.get('program_seed')!=a.program_seed or b.get('query_count')!=q: shared_invalid.append(f'bootstrap_identity_Q{q}')
  if set(b.get('per_seed',{}))!={'41','53','67'}: shared_invalid.append(f'seed_coverage_Q{q}')
  for seed,row in b.get('per_seed',{}).items():
   acc=row['accuracy']; h2ok=acc['teacher']>=.95 and acc['marker']>=.99
   h3ok=acc['mlp']>=.95 and acc['marker']>=.99
   H2[f'Q{q}:seed{seed}']={'adequacy_pass':h2ok,'teacher_accuracy':acc['teacher'],'marker_accuracy':acc['marker'],'development_retention_ci95_pp':row['teacher_minus_marker_pp']['ci95'],'descriptive_speed_ci95':row['marker_speedup_vs_teacher']['ci95']}
   H3[f'Q{q}:seed{seed}']={'adequacy_pass':h3ok,'mlp_accuracy':acc['mlp'],'marker_accuracy':acc['marker'],'development_retention_ci95_pp':row['mlp_minus_marker_pp']['ci95'],'descriptive_speed_ci95':row['marker_speedup_vs_mlp']['ci95']}
   if not h2ok: h2_fail.append(f'Q{q}:seed{seed}')
   if not h3ok: h3_fail.append(f'Q{q}:seed{seed}')
 h2status='NOT_RUN_INVALID' if shared_invalid else 'PASS_DEV_GATES' if not h2_fail else 'NOT_RUN_TEACHER_OR_MARKER_INADEQUATE'
 h3status='NOT_RUN_INVALID' if shared_invalid else 'PASS_DEV_GATES' if not h3_fail else 'NOT_RUN_MLP_OR_MARKER_INADEQUATE'
 out={'study_id':'R70','program_seed':a.program_seed,'status':'RECORDED','H2':H2,'H3':H3,'H2_status':h2status,'H3_status':h3status,'H2_errors':h2_fail,'H3_errors':h3_fail,'shared_errors':shared_invalid,'confirmation_authorized_H2':h2status=='PASS_DEV_GATES','confirmation_authorized_H3':h3status=='PASS_DEV_GATES','scope':'development adequacy only; performance and speed estimates are descriptive and cannot substitute for confirmation criteria'};dest=Path(a.report)
 if dest.exists(): raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R70','program_seed':a.program_seed,'H2':h2status,'H3':h3status,'shared_errors':len(shared_invalid)},sort_keys=True))
if __name__=='__main__':main()
