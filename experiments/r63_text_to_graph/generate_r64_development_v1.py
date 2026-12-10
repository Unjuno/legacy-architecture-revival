#!/usr/bin/env python3
"""R64 fresh development generator; no confirmation generation mode exists."""
import argparse,hashlib,itertools,json,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/'experiments/r63_text_to_graph/template_manifest_r64_v1.json'
REL=('contains','precedes','assigned_to','derived_from');SCHEMAS=tuple(itertools.permutations(REL,3))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def closure(edges,b1,b2,head):return {(head,s,t) for r1,s,m in edges if r1==b1 for r2,m2,t in edges if r2==b2 and m==m2}
def build(i,seed,manifest):
 rng=random.Random(f'R64-development-v1:{seed}:{i}');sid=i%24;b1,b2,h=SCHEMAS[sid];rev=(i//24)%2==1
 ids=['e'+hashlib.sha256(f'R64:{seed}:{i}:{j}'.encode()).hexdigest()[:12] for j in range(14)];rng.shuffle(ids)
 if rev:a,m,c=ids[2],ids[1],ids[0];d,e,f=ids[5],ids[4],ids[3];orientation='reverse'
 else:a,m,c=ids[0],ids[1],ids[2];d,e,f=ids[3],ids[4],ids[5];orientation='forward'
 raw=[(b1,a,m,'path1'),(b2,m,c,'path2'),(b1,d,e,'background'),(b2,e,f,'background')]
 for j,r in enumerate(REL):
  forward=(j%2==0)!=rev;s,t=(ids[6+2*j],ids[7+2*j]) if forward else (ids[7+2*j],ids[6+2*j]);raw.append((r,s,t,'background'))
 rng.shuffle(raw);facts=[]
 for j,(r,s,t,role) in enumerate(raw):
  tid=16+(i+j+REL.index(r))%4;facts.append({'fact_id':f'r64-{seed}-{i}-f{j}','text':manifest['fact_templates'][r][tid].format(a=s,b=t),'relation':r,'source':s,'target':t,'template_id':tid,'semantic_role':role})
 rule_tid=16+(i//48+sid)%4;rule={'text':manifest['rule_templates'][rule_tid].format(p1=b1,p2=b2,p3=h),'body1':b1,'body2':b2,'head':h,'template_id':rule_tid}
 der=closure([(x['relation'],x['source'],x['target']) for x in facts],b1,b2,h);queries=[]
 for t,label,depth in ((c,'TRUE',1),(f,'UNKNOWN',0)):
  # positive and negative target values are guaranteed by the two disjoint paths
  if label=='TRUE' and (h,a,t) not in der:raise RuntimeError('positive closure missing')
  if label=='UNKNOWN' and (h,a,t) in der:raise RuntimeError('negative closure present')
  qtid=16+(i+len(queries)+sid)%4;queries.append({'query_id':f'r64-{seed}-{i}-q{len(queries)}','text':manifest['query_templates'][qtid].format(p=h,a=a,b=t),'predicate':h,'source':a,'target':t,'answer':label,'proof_depth':depth,'template_id':qtid})
 rng.shuffle(queries)
 return {'cluster_id':f'r64-dev-{seed}-{i}','seed':seed,'split':'development','schema_id':sid,'path_orientation':orientation,'entities':sorted(ids),'rule':rule,'facts':facts,'queries':queries}
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--count',type=int,default=4800);p.add_argument('--seed',type=int,default=6416);a=p.parse_args()
 if a.count!=4800 or a.seed!=6416:raise ValueError('frozen to 4800 rows, seed 6416')
 out=Path(a.output)
 if out.exists():raise FileExistsError(out)
 m=json.loads(MANIFEST.read_text());out.parent.mkdir(parents=True,exist_ok=True)
 with out.open('w') as f:
  for i in range(a.count):f.write(json.dumps(build(i,a.seed,m),sort_keys=True)+'\n')
 print(json.dumps({'rows':a.count,'seed':a.seed,'split':'development_only','sha256':sha(out),'manifest_sha256':sha(MANIFEST)},sort_keys=True))
if __name__=='__main__':main()
