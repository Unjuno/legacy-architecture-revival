#!/usr/bin/env python3
"""Generate fresh R63 R-GCN H3 confirmation data after protocol commit."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).resolve().parent))
import generate_development_v1 as base
SEED=6312;COUNT=4800;MANIFEST=base.MANIFEST
def build(i,manifest):
 row=base.build_graph(i,SEED,manifest,split='development')
 for j,f in enumerate(row['facts']):
  tid=12+(i+j+base.RELATIONS.index(f['relation']))%4
  f['template_id']=tid
  f['text']=manifest['fact_templates'][f['relation']][tid].format(a=f['source'],b=f['target'])
 tid=12+(i//(2*len(base.SCHEMAS))+row['schema_id'])%4
 row['rule']['template_id']=tid
 row['rule']['text']=manifest['rule_templates'][tid].format(p1=row['rule']['body1'],p2=row['rule']['body2'],p3=row['rule']['head'])
 for j,q in enumerate(row['queries']):
  tid=12+(i+j+2*row['schema_id'])%4
  q['template_id']=tid
  q['text']=manifest['query_templates'][tid].format(p=q['predicate'],a=q['source'],b=q['target'])
 row['cluster_id']=f'h3rgcn-{SEED}-{i}';row['seed']=SEED;row['split']='confirmation'
 for j,f in enumerate(row['facts']):f['fact_id']=f'h3rgcn-{SEED}-{i}-f{j}'
 for j,q in enumerate(row['queries']):q['query_id']=f'h3rgcn-{SEED}-{i}-q{j}'
 return row
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
 manifest=json.loads(MANIFEST.read_text());out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
 if out.exists():raise FileExistsError(out)
 with out.open('x') as f:
  for i in range(COUNT):f.write(json.dumps(build(i,manifest),sort_keys=True)+'\n')
 print(json.dumps({'rows':COUNT,'seed':SEED,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}))
if __name__=='__main__':main()
