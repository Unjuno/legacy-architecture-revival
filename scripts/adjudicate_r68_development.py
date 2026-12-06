#!/usr/bin/env python3
"""R68 frozen per-program development gate; no confirmation outcomes."""
import argparse,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--program-seed',type=int,required=True);p.add_argument('--metrics',required=True);p.add_argument('--extraction-audit',required=True);p.add_argument('--report',required=True);a=p.parse_args();m=json.loads(Path(a.metrics).read_text());x=json.loads(Path(a.extraction_audit).read_text());errs=[];cells={}
 if m.get('study_id')!='R68' or m.get('split')!='development' or m.get('program_seed')!=a.program_seed:errs.append('metric_identity')
 if x.get('study_id')!='R68' or x.get('program_seed')!=a.program_seed or x.get('status')!='PASS':errs.append('extraction_audit')
 if set(m.get('per_seed',{}))!={'41','53','67'}:errs.append('seed_coverage')
 for seed,row in m.get('per_seed',{}).items():
  acc={r:float(row[r]['accuracy']) for r in ('teacher','marker','mlp')};ok=acc['teacher']>=.95 and acc['marker']>=.99 and acc['mlp']>=.95
  cells[seed]={'accuracy':acc,'teacher_adequacy_pass':acc['teacher']>=.95,'marker_dev_floor_pass':acc['marker']>=.99,'mlp_adequacy_pass':acc['mlp']>=.95}
  for route,threshold in (('teacher',.95),('marker',.99),('mlp',.95)):
   if acc[route]<threshold:errs.append(f'{route}_inadequate:{seed}')
 status='PASS_DEV_GATE' if not errs else 'NOT_RUN_EXTRACTION_INADEQUATE' if 'extraction_audit' in errs else 'NOT_RUN_TEACHER_INADEQUATE' if any(e.startswith('teacher_inadequate') for e in errs) else 'NOT_RUN_MLP_INADEQUATE' if any(e.startswith('mlp_inadequate') for e in errs) else 'NOT_RUN_CLASSICAL_INADEQUATE' if any(e.startswith('marker_inadequate') for e in errs) else 'NOT_RUN_INVALID'
 out={'study_id':'R68','program_seed':a.program_seed,'status':status,'confirmation_authorized':status=='PASS_DEV_GATE','per_seed':cells,'errors':errs,'scope':'train/dev adequacy only; no H3 confirmation outcome'};dest=Path(a.report)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R68','program_seed':a.program_seed,'status':status,'errors':len(errs)},sort_keys=True))
if __name__=='__main__':main()
