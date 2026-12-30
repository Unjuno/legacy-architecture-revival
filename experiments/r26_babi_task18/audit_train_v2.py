#!/usr/bin/env python3
"""R26 v2 train-only candidate audit with query-time prefix semantics."""
import argparse,hashlib,json,re,tarfile
from pathlib import Path

ARCHIVE_SHA='0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898'
MEMBER='tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt'
def sha(b):return hashlib.sha256(b).hexdigest()
def fact(text):
 m=re.fullmatch(r'The (.+) fits inside the (.+)\.',text)
 if m:return (m.group(2),m.group(1),'fits_inside')
 m=re.fullmatch(r'The (.+) is bigger than the (.+)\.',text)
 if m:return (m.group(1),m.group(2),'bigger_than')
 raise ValueError('unsupported fact')
def query(text):
 m=re.fullmatch(r'Does the (.+) fit in the (.+)\?',text)
 if m:return (m.group(2),m.group(1),'fit')
 m=re.fullmatch(r'Is the (.+) bigger than the (.+)\?',text)
 if m:return (m.group(1),m.group(2),'bigger')
 raise ValueError('unsupported query')
def worlds(text):
 result=[];cur=None
 for raw in text.splitlines():
  m=re.match(r'^(\d+)\s+(.*)$',raw)
  if not m:continue
  n=int(m.group(1));body=m.group(2)
  if n==1:
   if cur:result.append(cur)
   cur=[]
  if cur is None:raise ValueError('missing first world record')
  if '\t' in body:
   q,g,s=body.split('\t');cur.append({'kind':'query','line':n,'text':q,'gold':g,'support':[int(x) for x in s.split()]})
  else:cur.append({'kind':'fact','line':n,'text':body})
 if cur:result.append(cur)
 return result
def reach(adj,src,dst):
 seen={src};stack=[src]
 while stack:
  u=stack.pop()
  for v in adj.get(u,()):
   if v==dst:return True
   if v not in seen:seen.add(v);stack.append(v)
 return src==dst
def chain(edges,src,dst):
 for e in edges:
  for f in edges:
   if e and f and e[0]==src and e[1]==f[0] and f[1]==dst:return True
   if e and f and f[0]==src and f[1]==e[0] and e[1]==dst:return True
 return False
def audit(data):
 ws=worlds(data.decode());out=[];fact_counts={'fits_inside':0,'bigger_than':0};answers={'yes':0,'no':0};miss=0;bad_support=0;unsupported=0
 for wi,events in enumerate(ws):
  adj={};line_edge={}
  for ev in events:
   if ev['kind']=='fact':
    try:u,v,k=fact(ev['text'])
    except ValueError:unsupported+=1;continue
    adj.setdefault(u,set()).add(v);line_edge[ev['line']]=(u,v);fact_counts[k]+=1
    continue
   a,b,_=query(ev['text']);p='yes' if reach(adj,a,b) else 'no';answers[ev['gold']]+=1;miss+=p!=ev['gold']
   se=[line_edge.get(n) for n in ev['support']];want=(a,b) if ev['gold']=='yes' else (b,a);ok=chain(se,*want)
   if not ok:bad_support+=1
   out.append({'world_id':wi,'query_line':ev['line'],'gold':ev['gold'],'predicted':p,'support_lines':ev['support'],'support_orientation_valid':bool(ok)})
 total=max(1,len(out))
 return {'audit':'PASS' if miss==0 and bad_support==0 and unsupported==0 else 'FAIL','protocol':'R26 Task 18 prefix-aware transitive reachability candidate audit v2','source_member':MEMBER,'source_member_sha256':sha(data),'worlds':len(ws),'facts':sum(1 for w in ws for e in w if e['kind']=='fact'),'questions':len(out),'fact_surface_counts':fact_counts,'answer_counts':answers,'reachability_accuracy':1-miss/total,'prediction_mismatches':miss,'invalid_support_orientations':bad_support,'unsupported_rows':unsupported,'predictions':out}
def main():
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();ab=a.archive.read_bytes()
 if sha(ab)!=ARCHIVE_SHA:raise RuntimeError('source archive mismatch')
 with tarfile.open(a.archive,'r:gz') as tf:data=tf.extractfile(MEMBER).read()
 r=audit(data);r['archive_sha256']=sha(ab);r['attribution']='Facebook, Inc., bAbI tasks v1.2, CC BY 3.0';r['runner_sha256']=sha(Path(__file__).read_bytes())
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='predictions'}))
if __name__=='__main__':main()
