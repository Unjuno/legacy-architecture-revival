#!/usr/bin/env python3
"""Independent R67 confirmation audit against program closure and split isolation."""
import argparse,collections,hashlib,json
from pathlib import Path
import numpy as np
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def expected_rules(seed):
 rng=np.random.default_rng(seed);pairs=[(a,b) for a in range(4) for b in range(4)];perm=rng.permutation(16);return {pairs[int(perm[i])]:4+i//4 for i in range(16)}
def closure(edges,rules):
 by=collections.defaultdict(set)
 for s,r,t in edges:by[(s,int(r))].add(t)
 out=set()
 for s,r1,m in edges:
  for (a,b),h in rules.items():
   if int(r1)==a:
    for t in by[(m,b)]:out.add((s,h,t))
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',default='experiments/r67_multi_program/config.json');p.add_argument('--development-data',required=True);p.add_argument('--development-audit',required=True);p.add_argument('--confirmation-dir',required=True);p.add_argument('--dev-gates',nargs='+',required=True);p.add_argument('--report',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());devroot=Path(a.development_data);dev_audit=json.loads(Path(a.development_audit).read_text());root=Path(a.confirmation_dir);m=json.loads((root/'manifest.json').read_text());gate_rows=[json.loads(Path(q).read_text()) for q in a.dev_gates];gates={str(x['program_seed']):x for x in gate_rows};eligible=sorted(int(k) for k,v in gates.items() if v.get('status')=='PASS_DEV_GATE' and v.get('confirmation_authorized') is True);errs=[];entities=collections.defaultdict(set);data_hashes={};seen_clusters=set();seen_queries=set()
 if dev_audit.get('status')!='PASS' or dev_audit.get('study_id')!='R67':errs.append('development_audit')
 if m.get('study_id')!='R67' or m.get('stage')!='confirmation' or m.get('config_sha256')!=sha(a.config):errs.append('manifest_identity')
 if sorted(m.get('eligible_programs',[]))!=eligible:errs.append('eligible_program_set')
 if sorted(m.get('ineligible_programs',[]))!=sorted(set(cfg['program_seeds'])-set(eligible)):errs.append('ineligible_program_set')
 if len(gate_rows)!=len(cfg['program_seeds']) or len(gates)!=len(gate_rows) or set(gates)!={str(x) for x in cfg['program_seeds']}:errs.append('development_gate_coverage')
 for ps in cfg['program_seeds']:
  gate_path=next((Path(q) for q in a.dev_gates if int(json.loads(Path(q).read_text()).get('program_seed',-1))==ps),None)
  if gate_path is None or m.get('development_gate_sha256',{}).get(str(ps))!=sha(gate_path):errs.append(f'development_gate_hash:{ps}')
 listed={int(x['program_seed']):x for x in m.get('programs',[])}
 if set(listed)!=set(eligible):errs.append('program_coverage')
 expected_dirs={f'program_{x}' for x in eligible}
 if {x.name for x in root.iterdir() if x.is_dir()}!=expected_dirs:errs.append('unexpected_confirmation_directory')
 prior_entities=set()
 for ps in cfg['program_seeds']:
  for split in ('train','development'):
   for prior in read(devroot/f'program_{ps}'/f'{split}.jsonl'):prior_entities.update(prior['entities'])
 for ps in eligible:
  data=root/f'program_{ps}'/'confirmation.jsonl';oracle=root/f'program_{ps}'/'oracle_rule_table.json';rows=read(data);rules=expected_rules(ps);data_hashes[str(ps)]={'confirmation':sha(data)}
  if dev_audit.get('data_hashes',{}).get(str(ps),{}).get('train')!=sha(devroot/f'program_{ps}'/'train.jsonl') or dev_audit.get('data_hashes',{}).get(str(ps),{}).get('development')!=sha(devroot/f'program_{ps}'/'development.jsonl'):errs.append(f'development_hash:{ps}')
  dev_entities=set();dev_clusters=set()
  for split in ('train','development'):
   for prior in read(devroot/f'program_{ps}'/f'{split}.jsonl'):
    dev_entities.update(prior['entities']);dev_clusters.add(prior['cluster_id'])
  if item.get('program_config_sha256')!=sha(devroot/f'program_{ps}'/'teacher_config.json'):errs.append(f'program_config_hash:{ps}')
  if len(rows)!=cfg['split_clusters']['confirmation']:errs.append(f'row_count:{ps}')
  item=listed.get(ps,{})
  if item.get('data_sha256')!=sha(data) or item.get('oracle_sha256')!=sha(oracle):errs.append(f'hash:{ps}')
  oracle_rows=json.loads(oracle.read_text())['rules'];oracle_table={(int(x['body1']),int(x['body2'])):int(x['head']) for x in oracle_rows}
  if oracle_table!=rules:errs.append(f'oracle_table:{ps}')
  for row in rows:
   cid=row['cluster_id'];es=set(row['entities']);
   if not cid.startswith(f'r67_p{ps}_confirmation_') or len(es)!=len(row['entities']) or any(not e.startswith(f'r67p{ps}_co_') for e in es):errs.append(f'identity:{cid}')
   if cid in seen_clusters:errs.append(f'duplicate_cluster:{cid}')
   seen_clusters.add(cid)
   if len(es)<40 or len(es)>=64 or len(es)%2:errs.append(f'entity_count:{cid}')
   if cid in dev_clusters:errs.append(f'cluster_overlap:{cid}')
   if entities['confirmation']&es:errs.append(f'confirmation_entity_reuse:{cid}')
   entities['confirmation'].update(es)
   edges=[tuple(x) for x in row['edges']];qs=row['queries'];truth=closure(edges,rules);counts=collections.Counter((int(q['relation']),q['answer']) for q in qs)
   if len(edges)!=2*len(es)+8 or len(set(edges))!=len(edges) or len(qs)!=8 or any(int(e[1]) not in range(4) or e[0] not in es or e[2] not in es or e[0]==e[2] for e in edges):errs.append(f'shape:{cid}')
   if counts!={(h,'TRUE'):1 for h in range(4,8)}|{(h,'FALSE'):1 for h in range(4,8)}:errs.append(f'balance:{cid}')
   for q in qs:
    if (q['answer']=='TRUE')!=((q['source'],int(q['relation']),q['target']) in truth):errs.append(f'label:{cid}:{q.get("query_id")}')
    if q['source'] not in es or q['target'] not in es or q['source']==q['target'] or int(q['relation']) not in range(4,8) or q['answer'] not in ('TRUE','FALSE'):errs.append(f'query_schema:{cid}')
    if q['query_id'] in seen_queries:errs.append(f'duplicate_query:{q["query_id"]}')
    seen_queries.add(q['query_id'])
  if entities['confirmation']&dev_entities:errs.append(f'entity_split_overlap:{ps}')
 if entities['confirmation']&prior_entities:errs.append('any_confirmation_train_dev_entity_overlap')
 out={'study_id':'R67','status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:100],'eligible_programs':eligible,'confirmation_clusters':sum(x['clusters'] for x in listed.values()),'data_hashes':data_hashes,'development_audit_sha256':sha(a.development_audit),'manifest_sha256':sha(root/'manifest.json'),'config_sha256':sha(a.config)};rp=Path(a.report)
 if rp.exists():raise FileExistsError(rp)
 rp.parent.mkdir(parents=True,exist_ok=True);rp.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
