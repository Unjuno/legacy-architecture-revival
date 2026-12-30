#!/usr/bin/env python3
"""Apply the frozen per-program teacher/extraction/student development gates."""
import argparse,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--program-seed',type=int,required=True);p.add_argument('--metrics',required=True);p.add_argument('--extraction-audit',required=True);p.add_argument('--report',required=True);a=p.parse_args();m=json.loads(Path(a.metrics).read_text());x=json.loads(Path(a.extraction_audit).read_text());errs=[];per=m.get('per_seed',{})
 if m.get('study_id')!='R67' or x.get('study_id')!='R67' or x.get('program_seed')!=a.program_seed:errs.append('study_or_program_identity')
 if x.get('status')!='PASS':errs.append('extraction_inadequate')
 if set(per)!={'41','53','67'}:errs.append('teacher_seed_coverage')
 cells={}
 for seed,row in per.items():
  tc=float(row['teacher_accuracy']);sc=float(row['student_accuracy']);ok=tc>=.95 and sc>=.99
  cells[seed]={'teacher_accuracy':tc,'student_accuracy':sc,'teacher_adequacy_pass':tc>=.95,'student_development_floor_pass':sc>=.99,'program_seed':a.program_seed}
  if not tc>=.95:errs.append(f'teacher_inadequate:{seed}')
  if not sc>=.99:errs.append(f'student_inadequate:{seed}')
 status='PASS_DEV_GATE' if not errs else 'NOT_RUN_EXTRACTION_INADEQUATE' if 'extraction_inadequate' in errs else 'NOT_RUN_TEACHER_INADEQUATE' if any(e.startswith('teacher_inadequate') for e in errs) else 'NOT_RUN_STUDENT_INADEQUATE' if any(e.startswith('student_inadequate') for e in errs) else 'NOT_RUN_INVALID'
 out={'study_id':'R67','program_seed':a.program_seed,'status':status,'confirmation_authorized':status=='PASS_DEV_GATE','per_seed':cells,'errors':errs,'scope':'program-specific development gate; no confirmation result'};rp=Path(a.report)
 if rp.exists():raise FileExistsError(rp)
 rp.parent.mkdir(parents=True,exist_ok=True);rp.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R67','program_seed':a.program_seed,'status':status,'errors':len(errs)},sort_keys=True))
if __name__=='__main__':main()
