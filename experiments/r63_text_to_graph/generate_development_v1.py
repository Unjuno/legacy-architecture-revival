#!/usr/bin/env python3
"""R63 development-v1 generator frozen by the committed H1 preregistration. Confirmation writing is not implemented."""
from __future__ import annotations
import argparse, hashlib, itertools, json, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/'experiments/r63_text_to_graph/template_manifest_v1.json'
RELATIONS=('contains','precedes','assigned_to','derived_from')
SCHEMAS=tuple(itertools.permutations(RELATIONS,3))

def digest(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def closure(edges,b1,b2,head):
    return {(head,x,z) for r1,x,y in edges if r1==b1 for r2,y2,z in edges if r2==b2 and y==y2}
def degrees(edges):
    inc={};out={}
    for _,s,t in edges:out[s]=out.get(s,0)+1;inc[t]=inc.get(t,0)+1
    return inc,out

def build_graph(cluster:int,seed:int,manifest:dict,split='development'):
    """Build one graph cluster with a paired query; pure in-memory builder."""
    if split!='development':raise ValueError('development v1 generator is frozen to development only')
    rng=random.Random(f'R63-development-v1:{seed}:{cluster}')
    schema_id=cluster%len(SCHEMAS);b1,b2,head=SCHEMAS[schema_id]
    reverse=(cluster//len(SCHEMAS))%2==1
    slots=list(range(14));rng.shuffle(slots)
    entity={i:'e'+hashlib.sha256(f'{seed}:{cluster}:{i}'.encode()).hexdigest()[:12] for i in slots}
    if reverse:
        a,m,c=entity[2],entity[1],entity[0];d,e,f=entity[5],entity[4],entity[3];orientation='reverse'
    else:
        a,m,c=entity[0],entity[1],entity[2];d,e,f=entity[3],entity[4],entity[5];orientation='forward'
    # Two independent rule proofs and four isolated background edges.
    raw=[(b1,a,m,'path1',orientation),(b2,m,c,'path2',orientation),
         (b1,d,e,'alternative_path1',orientation),(b2,e,f,'alternative_path2',orientation)]
    for i,rel in enumerate(RELATIONS):
        forward=(i%2==0) != reverse
        s,t=(entity[6+2*i],entity[7+2*i]) if forward else (entity[7+2*i],entity[6+2*i])
        raw.append((rel,s,t,'background','forward' if forward else 'reverse'))
    edge_only=[(r,s,t) for r,s,t,_,_ in raw]
    derived=closure(edge_only,b1,b2,head)
    inc,out=degrees(edge_only)
    positive=[q for q in derived if q[0]==head and q[1]==a and inc.get(q[2],0)==inc.get(c,0) and out.get(q[2],0)==out.get(c,0)]
    negative=[(head,a,t) for t in entity.values() if (head,a,t) not in derived and inc.get(t,0)==inc.get(c,0) and out.get(t,0)==out.get(c,0)]
    if (head,a,c) not in positive or (head,a,f) not in negative:
        raise RuntimeError(f'matched-query condition failed for cluster {cluster}')
    query_pair=[(head,a,c,'TRUE',1),(head,a,f,'UNKNOWN',0)]
    rng.shuffle(query_pair);rng.shuffle(raw)
    facts=[]
    for j,(rel,s,t,role,direction) in enumerate(raw):
        template_id=8+(cluster+j+RELATIONS.index(rel))%4
        template=manifest['fact_templates'][rel][template_id]
        facts.append({'fact_id':f'dv-{seed}-{cluster}-f{j}','text':template.format(a=s,b=t),
          'relation':rel,'source':s,'target':t,'template_id':template_id,'semantic_role':role,'orientation':direction})
    rule_template_id=8+(cluster//(2*len(SCHEMAS))+schema_id)%4
    rule={'text':manifest['rule_templates'][rule_template_id].format(p1=b1,p2=b2,p3=head),
      'body1':b1,'body2':b2,'head':head,'template_id':rule_template_id}
    queries=[]
    for j,(pred,s,t,label,depth) in enumerate(query_pair):
        tid=8+(cluster+j+2*schema_id)%4
        queries.append({'query_id':f'dv-{seed}-{cluster}-q{j}',
          'text':manifest['query_templates'][tid].format(p=pred,a=s,b=t),
          'predicate':pred,'source':s,'target':t,'answer':label,'proof_depth':depth,'template_id':tid})
    return {'cluster_id':f'dv-{seed}-{cluster}','seed':seed,'split':'development','schema_id':schema_id,
      'path_orientation':orientation,'entities':sorted(entity.values()),'rule':rule,'facts':facts,'queries':queries}

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--count',type=int,default=4800);p.add_argument('--seed',type=int,default=6304);a=p.parse_args()
    if a.count!=4800 or a.seed!=6304:raise ValueError('development v1 is frozen to count=4800 and seed=6304')
    out=Path(a.output)
    if out.exists():raise FileExistsError(out)
    manifest=json.loads(MANIFEST.read_text());out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('w') as f:
        for i in range(a.count):f.write(json.dumps(build_graph(i,a.seed,manifest,split='development'),sort_keys=True)+'\n')
    print(json.dumps({'rows':a.count,'sha256':digest(out),'manifest_sha256':digest(MANIFEST),'seed':a.seed,'split':'development_only'},sort_keys=True))
if __name__=='__main__':main()
