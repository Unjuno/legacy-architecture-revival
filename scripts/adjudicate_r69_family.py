#!/usr/bin/env python3
"""Aggregate frozen R69 cell adjudications by registered query density."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--cell-reports',nargs='+',required=True);p.add_argument('--output',required=True);a=p.parse_args();cfg=json.loads((ROOT/'experiments/r69_query_density/config.json').read_text());cells=[json.loads(Path(x).read_text()) for x in a.cell_reports];byq={}
 for q in cfg['query_counts']:
  rows=[x for x in cells if x['query_count']==q];seeds=sorted(x['program_seed'] for x in rows);errors=[]
  if seeds!=cfg['program_seeds']:errors.append('program_coverage')
  ss=[x['status'] for x in rows]
  status='FAIL' if 'FAIL' in ss else ('NOT_RUN' if len(rows)!=3 or 'NOT_RUN' in ss else ('UNCERTAIN' if 'UNCERTAIN' in ss else 'PASS'))
  byq[str(q)]={'status':status,'passing_programs':seeds if status=='PASS' else [x['program_seed'] for x in rows if x['status']=='PASS'],'program_statuses':{str(x['program_seed']):x['status'] for x in rows},'errors':errors}
 passed=[int(q) for q,x in byq.items() if x['status']=='PASS'];overall='MIXED' if passed and any(x['status']!='PASS' for x in byq.values()) else ('PASS' if len(passed)==len(cfg['query_counts']) else ('FAIL' if all(x['status']=='FAIL' for x in byq.values()) else 'UNCERTAIN' if any(x['status']=='UNCERTAIN' for x in byq.values()) else 'NOT_RUN'))
 out={'study_id':'R69','overall_status':overall,'query_count_statuses':byq,'lowest_registered_passing_q':min(passed) if passed else None,'scope':'query-density scaling on three known synthetic programs; conditional H3 only','overall_goal_status':'ACTIVE'};dest=Path(a.output)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R69','overall_status':overall,'lowest_registered_passing_q':out['lowest_registered_passing_q']},sort_keys=True))
if __name__=='__main__':main()
