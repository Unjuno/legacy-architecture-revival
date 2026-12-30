#!/usr/bin/env python3
"""Independent graph, query-trace, partition-work and checksum audit."""
import argparse,hashlib,json,random
from collections import defaultdict
from pathlib import Path

SEEDS=(101,211,307,401,503,601,701,809,907,1009,1103,1201,1301,1409,1511,1601,1709,1801,1901,2003)
PARTITIONS=(4,8,16);N=64;ENTS=tuple(f'e{i:02d}' for i in range(16));MAXD=8
MAPS=('random_predicates','component_colocation','degree_greedy')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def regenerate(seed):
 rng=random.Random(seed);edges=[]
 for q in range(1,N):
  lo=max(0,q-4)
  for a in sorted(rng.sample(range(lo,q),rng.randint(1,min(4,q-lo)))):edges.append({'antecedent':a,'consequent':q})
 facts=[]
 for p in range(8):
  for e in ENTS:
   if rng.random()<.35:facts.append([p,e])
 return {'seed':seed,'predicates':N,'entities':list(ENTS),'rules':edges,'facts':facts,'queries':[[p,e] for p in range(32,64) for e in ENTS],'max_depth':MAXD}
def make_owners(kb,pcount,policy):
 degree=[0]*N
 for r in kb['rules']:degree[r['antecedent']]+=1;degree[r['consequent']]+=1
 if policy=='random_predicates':
  rr=random.Random(kb['seed']*1000003+pcount*97);return [rr.randrange(pcount) for _ in range(N)]
 if policy=='degree_greedy':
  loads=[0]*pcount;out=[0]*N
  for v in sorted(range(N),key=lambda z:(-degree[z],z)):
   target=min(range(pcount),key=lambda z:(loads[z],z));out[v]=target;loads[target]+=degree[v]+1
  return out
 parent=list(range(N))
 def root(v):
  if parent[v]!=v:parent[v]=root(parent[v])
  return parent[v]
 for edge in kb['rules']:
  a,b=root(edge['antecedent']),root(edge['consequent'])
  if a!=b:parent[b]=a
 groups=defaultdict(list)
 for v in range(N):groups[root(v)].append(v)
 loads=[0]*pcount;out=[0]*N
 for comp in sorted(groups.values(),key=lambda c:(-sum(degree[v]+1 for v in c),min(c))):
  target=min(range(pcount),key=lambda z:(loads[z],z));weight=sum(degree[v]+1 for v in comp)
  for v in comp:out[v]=target
  loads[target]+=weight
 return out
def independent_trace(kb,owners,pcount,q):
 facts=set(map(tuple,kb['facts']));rules=defaultdict(list)
 for rid,edge in enumerate(kb['rules']):rules[edge['consequent']].append((rid,edge['antecedent']))
 best_depth={};work=[0]*pcount;visits=checks=messages=0
 def solve(pred,ent,depth):
  nonlocal visits,checks,messages
  key=(pred,ent)
  if key in best_depth and best_depth[key]<=depth:return False
  best_depth[key]=depth;visits+=1;work[owners[pred]]+=1
  if (pred,ent) in facts:return True
  if depth>=MAXD:return False
  for _,ant in rules[pred]:
   checks+=1;work[owners[pred]]+=1
   if owners[pred]!=owners[ant]:messages+=1;work[owners[ant]]+=1
   if solve(ant,ent,depth+1):return True
  return False
 answer=solve(int(q[0]),q[1],0)
 return {'answer':answer,'predicate_visits':visits,'rule_checks':checks,'cross_owner_activations':messages,'partition_work':work}
def bottom_up_answers(kb):
 reached=set(map(tuple,kb['facts']));front=set(reached)
 for _ in range(MAXD):
  nxt={(r['consequent'],entity) for r in kb['rules'] for ant,entity in front if r['antecedent']==ant}-reached
  if not nxt:break
  reached.update(nxt);front=nxt
 return reached
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);a=ap.parse_args();root=a.run
 theories=[json.loads(root.joinpath('theories.json').read_text())][0]
 expected=[regenerate(s) for s in SEEDS];fail=[]
 if theories!=expected:fail.append(('theory_regeneration_mismatch',))
 preds=[json.loads(x) for x in root.joinpath('query_traces.jsonl').read_text().splitlines()]
 summ=json.loads(root.joinpath('summary.json').read_text());by={(x['seed'],x['partitions'],x['mapping'],x['query_id']):x for x in preds}
 if len(preds)!=len(SEEDS)*len(PARTITIONS)*len(MAPS)*len(expected[0]['queries']):fail.append(('row_count',len(preds)))
 computed={}
 for kb in expected:
  oracle=bottom_up_answers(kb)
  for pcount in PARTITIONS:
   for mapping in MAPS:
    owners=make_owners(kb,pcount,mapping);total=[0]*pcount;counts={'positive_answers':0,'predicate_visits':0,'rule_checks':0,'cross_owner_activations':0}
    for qi,q in enumerate(kb['queries']):
     key=(kb['seed'],pcount,mapping,qi);row=by.get(key);actual=independent_trace(kb,owners,pcount,q)
     if row is None or any(row.get(k)!=v for k,v in actual.items()) or row.get('query')!=q:fail.append(('trace_mismatch',key))
     if actual['answer']!=((q[0],q[1]) in oracle):fail.append(('bottom_up_answer_mismatch',key))
     if row:
      for j,v in enumerate(actual['partition_work']):total[j]+=v
      counts['positive_answers']+=int(actual['answer']);counts['predicate_visits']+=actual['predicate_visits'];counts['rule_checks']+=actual['rule_checks'];counts['cross_owner_activations']+=actual['cross_owner_activations']
    mean=sum(total)/pcount;ratio=max(total)/mean if mean else 1.0
    rec={'seed':kb['seed'],'partitions':pcount,'mapping':mapping,'query_count':len(kb['queries']),**counts,'payload_bytes_upper_bound':16*counts['cross_owner_activations'],'partition_work':total,'max_mean_work_ratio':ratio}
    computed[(kb['seed'],pcount,mapping)]=rec
    match=next((x for x in summ['summary'] if (x['seed'],x['partitions'],x['mapping'])==(kb['seed'],pcount,mapping)),None)
    if match!=rec:fail.append(('summary_mismatch',(kb['seed'],pcount,mapping)))
 if len(by)!=len(preds):fail.append(('duplicate_query_keys',len(by),len(preds)))
 checks={}
 for line in root.joinpath('SHA256SUMS').read_text().splitlines():
  expected_hash,name=line.split('  ',1);checks[name]=digest(root/name)==expected_hash
 if not all(checks.values()) or len(checks)!=4:fail.append(('checksum_mismatch',checks))
 cells=0
 for seed in SEEDS:
  for pcount in PARTITIONS:
   rnd=computed[(seed,pcount,'random_predicates')];co=computed[(seed,pcount,'component_colocation')]
   cells+=int(rnd['max_mean_work_ratio']<co['max_mean_work_ratio'] and rnd['cross_owner_activations']>co['cross_owner_activations'])
 decision='MAPPING_TRADEOFF_PASS' if cells==len(SEEDS)*len(PARTITIONS) else 'MAPPING_TRADEOFF_FAIL'
 result={'status':'MAPPING_AUDIT_FAIL' if fail else 'MAPPING_AUDIT_PASS','tradeoff_decision':decision,'random_better_balance_and_more_messages_cells':cells,'paired_cells':len(SEEDS)*len(PARTITIONS),'queries_recomputed':len(preds),'checksum_checks':checks,'failure_count':len(fail),'first_failures':fail[:20]}
 (root/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));raise SystemExit(bool(fail))
if __name__=='__main__':main()
