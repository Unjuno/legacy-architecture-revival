#!/usr/bin/env python3
"""Frozen per-program R67 confirmation gate adjudicator."""
import argparse,json
from pathlib import Path
def load(p):return json.loads(Path(p).read_text())
def main():
 p=argparse.ArgumentParser();p.add_argument('--program-seed',type=int,required=True);p.add_argument('--dev-gate',required=True);p.add_argument('--extraction-audit');p.add_argument('--metrics');p.add_argument('--bootstrap');p.add_argument('--outcome-audit');p.add_argument('--memory-audit');p.add_argument('--memory');p.add_argument('--report',required=True);a=p.parse_args();dg=load(a.dev_gate);cells={};errs=[]
 if dg.get('status')!='PASS_DEV_GATE' or not dg.get('confirmation_authorized'):
  status=dg.get('status','NOT_RUN_INVALID')
 else:
  required={'extraction-audit':a.extraction_audit,'metrics':a.metrics,'bootstrap':a.bootstrap,'outcome-audit':a.outcome_audit,'memory-audit':a.memory_audit,'memory':a.memory};missing=[k for k,v in required.items() if not v]
  if missing:raise ValueError('eligible program requires confirmation evidence inputs: '+','.join(missing))
  xa=load(a.extraction_audit);outcome=load(a.outcome_audit);ma=load(a.memory_audit);m=load(a.metrics);b=load(a.bootstrap);mem=[json.loads(x) for x in Path(a.memory).read_text().splitlines() if x]
  if xa.get('status')!='PASS' or outcome.get('status')!='PASS' or ma.get('status')!='PASS':status='NOT_RUN_AUDIT_FAILURE';errs.append('required_audit_not_pass')
  elif m.get('study_id')!='R67' or m.get('split')!='confirmation' or m.get('program_seed')!=a.program_seed or b.get('program_seed')!=a.program_seed:status='NOT_RUN_INVALID';errs.append('metric_identity')
  else:
   memory={(int(x['program_seed']),x['route'],int(x['seed'])):x for x in mem};mismatch=[]
   for seed in (41,53,67):
    t=memory.get((a.program_seed,'teacher',seed));s=memory.get((a.program_seed,'student',seed));sk=str(seed)
    if t is None or s is None or t.get('artifact_sha256')!=m.get('teacher_checkpoints',{}).get(sk,{}).get('sha256') or s.get('artifact_sha256')!=m.get('runtime_table_sha256',{}).get(sk) or t.get('data_sha256')!=m.get('data_sha256') or s.get('data_sha256')!=m.get('data_sha256'):mismatch.append(seed)
   if mismatch:status='NOT_RUN_AUDIT_FAILURE';errs.append(f'memory_artifact_mismatch:{mismatch}')
   else:
    status='PASS'
    for seed in (41,53,67):
     sk=str(seed);cell=m['per_seed'][sk];boot=b['bootstrap'][sk];ratio=m['timing'][sk]['student']['throughput_clusters_s']/m['timing'][sk]['teacher']['throughput_clusters_s'];t=memory[(a.program_seed,'teacher',seed)];s=memory[(a.program_seed,'student',seed)];teacher_ok=cell['teacher_accuracy']>=.95;point_ok=cell['student_accuracy']>=cell['teacher_accuracy']-.01;ci_ok=boot['ci95_pp'][1]<=1.;speed_ok=ratio>=2.;bytes_t=m['teacher_checkpoints'][sk]['bytes'];bytes_s=m['rule_table_serialized_bytes'][sk];rss_ok=s['peak_rss_kib']<=t['peak_rss_kib'];size_ok=bytes_s<=bytes_t
     cells[sk]={'teacher_accuracy':cell['teacher_accuracy'],'student_accuracy':cell['student_accuracy'],'teacher_minus_student_pp':boot['teacher_minus_student_pp'],'ci95_pp':boot['ci95_pp'],'throughput_ratio_student_over_teacher':ratio,'teacher_accuracy_pass':teacher_ok,'point_retention_pass':point_ok,'paired_ci_pass':ci_ok,'throughput_pass':speed_ok,'table_bytes':bytes_s,'teacher_checkpoint_bytes':bytes_t,'student_peak_rss_kib':s['peak_rss_kib'],'teacher_peak_rss_kib':t['peak_rss_kib'],'rss_pass':rss_ok,'size_pass':size_ok}
     if not teacher_ok or not point_ok or not speed_ok or not rss_ok or not size_ok:status='FAIL';errs.append(f'hard_gate:{seed}')
     elif not ci_ok and status=='PASS':status='UNCERTAIN';errs.append(f'ci_boundary:{seed}')
 out={'study_id':'R67','program_seed':a.program_seed,'status':status,'per_seed':cells,'errors':errs,'overall_scope':'one of three independently sampled synthetic balanced one-step programs','overall_goal_status':'ACTIVE'};rp=Path(a.report)
 if rp.exists():raise FileExistsError(rp)
 rp.parent.mkdir(parents=True,exist_ok=True);rp.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R67','program_seed':a.program_seed,'status':status},sort_keys=True))
if __name__=='__main__':main()
