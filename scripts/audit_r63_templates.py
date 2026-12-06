#!/usr/bin/env python3
"""Pre-generation R63 manifest integrity and normalized overlap audit."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CURRENT=ROOT/'experiments/r63_text_to_graph/template_manifest_v1.json'
PRIOR=[ROOT/'experiments/r18_minilm_h1/template_manifest_v1.json',ROOT/'experiments/faustus_r19/template_manifest_v1.json',ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json']

def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s:str)->str:
    s=re.sub(r'\{(?:a|b|p|p1|p2|p3)\}','ENTITY',s.casefold())
    return ' '.join(re.sub(r'[^a-z0-9]+',' ',s).split())
def entries(m:dict):
    out=[]
    for rel,ts in m['fact_templates'].items():out += [(f'fact:{rel}',i,t) for i,t in enumerate(ts)]
    out += [('rule',i,t) for i,t in enumerate(m['rule_templates'])]
    out += [('query',i,t) for i,t in enumerate(m['query_templates'])]
    return out
def legacy(path:Path):
    m=json.loads(path.read_text())
    if 'templates' in m:return [(f'fact:{rel}',i,t) for rel,ts in m['templates'].items() for i,t in enumerate(ts)]
    return [(f'fact:{rel}',i,t) for rel,ts in m.get('templates',{}).items() for i,t in enumerate(ts)]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args()
    m=json.loads(CURRENT.read_text());now=entries(m); errs=[]
    if any(len(m['fact_templates'].get(r,[]))!=16 for r in ('contains','precedes','assigned_to','derived_from')):errs.append('fact_template_count')
    if len(m['rule_templates'])!=16:errs.append('rule_template_count')
    if len(m['query_templates'])!=16:errs.append('query_template_count')
    if len({norm(t) for _,_,t in now})!=len(now):errs.append('duplicate_normalized')
    for role,_,t in now:
        fields=set(re.findall(r'\{[^{}]+\}',t)); expected={'{a}','{b}'} if role.startswith('fact:') else {'{p1}','{p2}','{p3}'} if role=='rule' else {'{p}','{a}','{b}'}
        if fields!=expected:errs.append(f'placeholder:{role}')
    splits=m['split_lineage']
    if splits!={'train':list(range(8)),'development':list(range(8,12)),'confirmation':list(range(12,16))}:errs.append('split_lineage')
    overlap_reports=[]
    for path in PRIOR:
        old={norm(t) for _,_,t in legacy(path)}; common=sorted({norm(t) for _,_,t in now}&old)
        overlap_reports.append({'path':str(path.relative_to(ROOT)),'sha256':sha(path),'exact_normalized_overlaps':len(common),'overlap_hashes':[hashlib.sha256(x.encode()).hexdigest() for x in common]})
        if common:errs.append('overlap:'+path.name)
    report={'status':'PASS_PRE_DATA_TEMPLATE_AUDIT' if not errs else 'FAIL_PRE_DATA_TEMPLATE_AUDIT','template_count':len(now),'counts':{'facts':{r:len(ts) for r,ts in m['fact_templates'].items()},'rules':len(m['rule_templates']),'queries':len(m['query_templates'])},'manifest_sha256':sha(CURRENT),'prior':overlap_reports,'errors':errs,'data_generated':False,'semantic_validity':'NOT_ESTABLISHED_BY_SCRIPT'}
    Path(args.output).parent.mkdir(parents=True,exist_ok=True);Path(args.output).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
