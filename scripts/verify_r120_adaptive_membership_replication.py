#!/usr/bin/env python3
"""Independent R120 verifier; rebuilds adaptive/random membership routes."""
import argparse,hashlib,importlib.util,json,random
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'experiments/faustus_minimal/dfa_reconstruction/r110_family_generalization.py';PRO=ROOT/'research/R120_ADAPTIVE_DFA_MEMBERSHIP_REPLICATION_PREREGISTRATION_20261226.md';RH='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c';BOOT=120202612;DRAWS=10000;QS=(12,16,24,32);SEED=1202026
sp=importlib.util.spec_from_file_location('r110_verify_r120',R);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def active(bits,unused,pos):
 n=bits.bit_count();best=-1;choice=None
 for q in unused:
  k=(bits&pos[q]).bit_count();v=min(k,n-k)
  if v>best:best=v;choice=q
 return choice
def interval(d):
 a=np.asarray(d,dtype=np.float64);g=np.random.Generator(np.random.PCG64(BOOT));v=np.empty(DRAWS)
 for i in range(DRAWS):v[i]=a[g.integers(0,len(a),size=len(a))].mean()
 return [float(np.quantile(v,.025)),float(np.quantile(v,.975))]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data',required=True);ap.add_argument('--summary',required=True);ap.add_argument('--routes',required=True);ap.add_argument('--out',required=True);a=ap.parse_args();d=json.loads(Path(a.data).read_text());s=json.loads(Path(a.summary).read_text());routes=json.loads(Path(a.routes).read_text())
 assert sha(R)==RH and d['status']=='R120_TASKS' and d['r110_sha256']==RH and d['protocol_sha256']==sha(PRO)==s['protocol_sha256'] and d['runner_sha256']==s['runner_sha256'] and s['data_sha256']==sha(a.data)
 cat=m.build_catalog();assert len(cat)==56014 and len(d['tasks'])==1536
 selected=[]
 for b in range(1,4):selected.extend(random.Random(SEED+10007*b).sample(range(len(cat)),512))
 assert [x['catalog_index'] for x in d['tasks']]==selected
 assert d['independent_block_seed_offsets']==[10007,20014,30021]
 assert all(len({x['catalog_index'] for x in d['tasks'] if x['block']==b})==512 for b in range(1,4))
 packed=m.outcome_table(cat);table,pos,full=packed[2],packed[3],packed[4];assert len(routes)==1536
 for task,saved in zip(d['tasks'],routes):
  assert saved['task_id']==task['task_id'] and saved['catalog_index']==task['catalog_index'] and saved['block']==task['block']
  idx=int(task['catalog_index']);rr=random.Random(SEED+1000003*idx+7919);assert task['initial_word_ids']==sorted(rr.sample(range(511),12))
  for arm in ('random','active'):
   got=saved['query_ids'][arm];assert got['initial']==task['initial_word_ids']
   init=set(got['initial']);rng=random.Random(SEED+5000003*idx+131);rand=[q for q in range(511) if q not in init];rng.shuffle(rand)
   bits=full;asked=set(init)
   for q in got['initial']:bits &= pos[q] if int(table[idx,q]) else full^pos[q]
   checks={12:bits};extras=[];cursor=0
   for budget in range(13,33):
    q=(rand[cursor] if arm=='random' else active(bits,[z for z in range(511) if z not in asked],pos))
    if arm=='random':cursor+=1
    if arm=='active':assert q not in asked
    y=int(table[idx,q]);asked.add(q);extras.append(q);bits &= pos[q] if y else full^pos[q]
    if budget in QS:checks[budget]=bits
   assert got['extra']==extras and got['answers']==[int(table[idx,q]) for q in extras]
   for budget in QS:
    z=saved['policies'][arm][str(budget)];ids=list(m.candidate_indices(checks[budget]));truth=cat[idx]
    assert ids[0]==z["chosen_catalog_index"] and idx in ids
    assert len(ids)==z['candidate_count'] and (idx in ids)==z['target_in_candidates']
    assert bool(m.equivalent(cat[ids[0]][:2],truth[:2]))==z['exact_language'] and (len(ids)==1)==z['unique_candidate']
  bits=full;asked=set(task['initial_word_ids'])
  for q in task['initial_word_ids']:bits &= pos[q] if int(table[idx,q]) else full^pos[q]
  for q in saved['query_ids']['active']['extra']:
   expected=active(bits,[z for z in range(511) if z not in asked],pos);assert q==expected
   bits &= pos[q] if int(table[idx,q]) else full^pos[q];asked.add(q)
 per={}
 for b in range(1,4):
  rows=[x for x in routes if x['block']==b];per[str(b)]={}
  for q in QS:
   delta=[int(x['policies']['active'][str(q)]['exact_language'])-int(x['policies']['random'][str(q)]['exact_language']) for x in rows];ref=s['per_block'][str(b)][str(q)]['active_minus_random']
   assert abs(np.mean(delta)-ref['mean'])<1e-12 and np.allclose(interval(delta),ref['ci95'],rtol=0,atol=1e-12)
   per[str(b)][str(q)]={'active_minus_random_mean':float(np.mean(delta)),'ci95':interval(delta)}
 report={'status':'PASS_R120_DATA_AND_ROUTE_AUDIT','grammar_size':len(cat),'task_n':len(routes),'blocks':3,'rows_per_block':512,'budgets':list(QS),'route_arms_rechecked':len(routes)*2,'test_rows_generated':False,'data_sha256':sha(a.data),'summary_sha256':sha(a.summary),'routes_sha256':sha(a.routes),'per_block_contrasts':per}
 Path(a.out).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
