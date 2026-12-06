#!/usr/bin/env python3
"""Aggregate all R68 registered program statuses."""
import argparse,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--program-reports',nargs='+',required=True);p.add_argument('--report',required=True);a=p.parse_args();rows=[json.loads(Path(x).read_text()) for x in a.program_reports];seeds=[int(x['program_seed']) for x in rows];errs=[]
 if sorted(seeds)!=[6713,6733,6761] or len(set(seeds))!=3:errs.append('program_coverage')
 statuses={int(x['program_seed']):x['status'] for x in rows}
 if errs:status='NOT_RUN'
 elif any(x=='FAIL' for x in statuses.values()):status='FAIL'
 elif any(x.startswith('NOT_RUN') for x in statuses.values()):status='NOT_RUN'
 elif any(x=='UNCERTAIN' for x in statuses.values()):status='UNCERTAIN'
 elif all(x=='PASS' for x in statuses.values()):status='PASS'
 else:status='NOT_RUN';errs.append('unknown_status')
 out={'study_id':'R68','program_family_status':status,'program_statuses':statuses,'program_reports':{str(x['program_seed']):x for x in rows},'errors':errs,'scope':'three fresh synthetic balanced nonrecursive one-step programs','overall_goal_status':'ACTIVE'};dest=Path(a.report)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R68','program_family_status':status},sort_keys=True))
if __name__=='__main__':main()
