#!/usr/bin/env python3
"""Apply the frozen per-size H2 retention and route-throughput gates."""
import argparse,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--metrics',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--data-audit',required=True);p.add_argument('--outcome-audit',required=True);p.add_argument('--memory-audit',required=True);p.add_argument('--memory',required=True);p.add_argument('--report',required=True);a=p.parse_args();m=json.loads(Path(a.metrics).read_text());b=json.loads(Path(a.bootstrap).read_text());da=json.loads(Path(a.data_audit).read_text());oa=json.loads(Path(a.outcome_audit).read_text());ma=json.loads(Path(a.memory_audit).read_text());mem=[json.loads(x) for x in Path(a.memory).read_text().splitlines() if x];errors=[];warnings=[];seed_results={};screen='PASS'
 if da.get('status')!='PASS' or oa.get('status')!='PASS' or ma.get('status')!='PASS':screen='NOT_ADJUDICATED';errors.append('independent_audit_not_pass')
 memory={(x['route'],int(x['seed'])):x for x in mem}
 for seed,by_n in m['per_seed'].items():
  seed_results[seed]={}
  for n,cell in by_n.items():
   boot=b['per_seed'][seed][n];ratio=cell['timing']['student']['throughput_clusters_s']/cell['timing']['teacher']['throughput_clusters_s'];quality=(cell['teacher_accuracy']>=.95 and cell['student_accuracy']>=cell['teacher_accuracy']-.01 and boot['ci95_pp'][1]<=1.0);speed=ratio>=2.0;valid=cell['oracle_accuracy']==1.0
   seed_results[seed][n]={'teacher_accuracy':cell['teacher_accuracy'],'student_accuracy':cell['student_accuracy'],'oracle_accuracy':cell['oracle_accuracy'],'teacher_minus_student_pp':boot['teacher_minus_student_pp'],'paired_ci95_pp':boot['ci95_pp'],'throughput_ratio_student_over_teacher':ratio,'quality_pass':quality,'throughput_pass':speed,'oracle_valid':valid}
   if not valid and screen!='NOT_ADJUDICATED':screen='NOT_ADJUDICATED';errors.append(f'oracle_invalid:{seed}:{n}')
   elif not quality or not speed:
    if screen=='PASS':screen='FAIL'
  t=memory.get(('teacher',int(seed)));s=memory.get(('student',int(seed)))
  if t is None or s is None or t.get('entity_count')!=1024 or s.get('entity_count')!=1024 or t.get('clusters')!=100 or s.get('clusters')!=100:warnings.append(f'memory_missing:{seed}')
out={'study_id':'R66','scale_screen_status':screen,'per_seed':seed_results,'memory_measurements':memory,'errors':errors,'warnings':warnings,'scope':'one hidden synthetic relation-composition program; scale sensitivity only; not broad H2 confirmation, H1, H3 or historical-cause evidence','overall_goal_status':'ACTIVE'};Path(a.report).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R66','scale_screen_status':screen,'errors':len(errors),'warnings':len(warnings)},sort_keys=True))
if __name__=='__main__':main()
