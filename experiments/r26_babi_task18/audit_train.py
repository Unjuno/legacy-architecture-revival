#!/usr/bin/env python3
"""Train-only mechanics audit for bAbI Task 18 size-order semantics."""
import argparse,hashlib,json,re,tarfile
from pathlib import Path

ARCHIVE_SHA='0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898'
MEMBER='tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt'

def sha(b):return hashlib.sha256(b).hexdigest()
def edge_from_fact(text):
 m=re.fullmatch(r'The (.+) fits inside the (.+)\.',text)
 if m:return (m.group(2),m.group(1)) # larger -> smaller
 m=re.fullmatch(r'The (.+) is bigger than the (.+)\.',text)
 if m:return (m.group(1),m.group(2))
 raise ValueError('unsupported fact surface')
def query_pair(text):
 m=re.fullmatch(r'Does the (.+) fit in the (.+)\?',text)
 if m:return (m.group(2),m.group(1)) # seek larger -> smaller
 m=re.fullmatch(r'Is the (.+) bigger than the (.+)\?',text)
 if m:return (m.group(1),m.group(2))
 raise ValueError('unsupported query surface')
def shortest_path(adj,start,target):
 todo=[start];prev={start:None}
 for u in todo:
  if u==target:break
  for v in sorted(adj.get(u,())):
   if v not in prev:prev[v]=u;todo.append(v)
 if target not in prev:return None
 path=[];v=target
 while prev[v] is not None:path.append((prev[v],v));v=prev[v]
 return list(reversed(path))
def parse_worlds(text):
 worlds=[];w=None
 for raw in text.splitlines():
  m=re.match(r'^(\d+)\s+(.*)$',raw)
  if not m:continue
  no=int(m.group(1));body=m.group(2)
  if no==1:
   if w:worlds.append(w)
   w={'facts':{},'questions':[]}
  if w is None:raise ValueError('first record must start world')
  if '\t' in body:
   q,answer,support=body.split('\t');w['questions'].append({'line':no,'text':q,'gold':answer,'support':[int(x) for x in support.split()]})
  else:w['facts'][no]=body
 if w:worlds.append(w)
 return worlds
def audit(data):
 worlds=parse_worlds(data.decode());out=[];fc={};qc={};ans={'yes':0,'no':0};mismatch=0;supportbad=0;unsupported=0
 for wi,w in enumerate(worlds):
  adj={};line_edges={}
  for no,txt in w['facts'].items():
   try:e=edge_from_fact(txt)
   except ValueError:unsupported+=1;continue
   line_edges[no]=e;adj.setdefault(e[0],set()).add(e[1]);key='fits_inside' if ' fits inside the ' in txt else 'bigger_than';fc[key]=fc.get(key,0)+1
  for q in w['questions']:
   a,b=query_pair(q['text']);path=shortest_path(adj,a,b);pred='yes' if path is not None and len(path)==2 else 'no';ans[q['gold']]=ans.get(q['gold'],0)+1
   mismatch+=pred!=q['gold']
   support_edges=[line_edges.get(n) for n in q['support']]
   valid=(len(support_edges)==2 and None not in support_edges and ((support_edges[0][0]==a and support_edges[0][1]==support_edges[1][0] and support_edges[1][1]==b) or (support_edges[1][0]==a and support_edges[1][1]==support_edges[0][0] and support_edges[0][1]==b)))
   if pred=='yes' and not valid:supportbad+=1
   out.append({'world_id':wi,'query_line':q['line'],'gold':q['gold'],'predicted':pred,'support_lines':q['support'],'support_forms_valid_path':bool(valid)})
 return {'audit':'PASS' if mismatch==0 and unsupported==0 and supportbad==0 else 'FAIL','source_member':MEMBER,'source_member_sha256':sha(data),'worlds':len(worlds),'facts':sum(len(w['facts']) for w in worlds),'questions':len(out),'fact_surface_counts':fc,'answer_counts':ans,'exact_two_hop_accuracy':1-mismatch/max(1,len(out)),'prediction_mismatches':mismatch,'unsupported_fact_rows':unsupported,'invalid_gold_support_paths':supportbad,'predictions':out}
def main():
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();ab=a.archive.read_bytes()
 if sha(ab)!=ARCHIVE_SHA:raise RuntimeError('pinned bAbI archive mismatch')
 with tarfile.open(a.archive,'r:gz') as tf:data=tf.extractfile(MEMBER).read()
 r=audit(data);r['archive_sha256']=sha(ab);r['attribution']='Facebook, Inc., bAbI tasks v1.2, CC BY 3.0'
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='predictions'}))
if __name__=='__main__':main()
