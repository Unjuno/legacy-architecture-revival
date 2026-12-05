#!/usr/bin/env python3
"""Independent O(V+E) two-hop audit for bAbI Task 18 training member."""
import argparse,hashlib,json,re,tarfile
from pathlib import Path

ARCHIVE_SHA='0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898'
MEMBER='tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt'
ROOT=Path(__file__).resolve().parents[1]
def h(b):return hashlib.sha256(b).hexdigest()
def directed(text):
 m=re.fullmatch(r'The (.+) fits inside the (.+)\.',text)
 if m:return m.group(2),m.group(1)
 m=re.fullmatch(r'The (.+) is bigger than the (.+)\.',text)
 if m:return m.group(1),m.group(2)
 return None
def wanted(text):
 m=re.fullmatch(r'Does the (.+) fit in the (.+)\?',text)
 if m:return m.group(2),m.group(1)
 m=re.fullmatch(r'Is the (.+) bigger than the (.+)\?',text)
 if m:return m.group(1),m.group(2)
 return None
def independent(raw):
 rows=[];world=[];adj={};line_edges={};wid=-1
 for ln in raw.decode().splitlines():
  m=re.match(r'^(\d+)\s+(.*)$',ln)
  if not m:continue
  no=int(m.group(1));content=m.group(2)
  if no==1:
   if world:rows.extend(world)
   wid+=1;world=[];adj={};line_edges={}
  if '\t' not in content:
   e=directed(content)
   if e is None:raise ValueError('unrecognized fact: '+content)
   line_edges[no]=e;adj.setdefault(e[0],set()).add(e[1]);continue
  q,gold,refs=content.split('\t');pair=wanted(q)
  if pair is None:raise ValueError('unrecognized query: '+q)
  src,dst=pair
  # A shortest path of exactly two edges exists iff a 2-edge path exists and no direct edge exists.
  reach2=any(dst in adj.get(mid,()) for mid in adj.get(src,()))
  direct=dst in adj.get(src,())
  pred='yes' if reach2 and not direct else 'no'
  ref=[int(x) for x in refs.split()];edges=[line_edges.get(x) for x in ref]
  proof=(len(edges)==2 and None not in edges and ((edges[0][0]==src and edges[0][1]==edges[1][0] and edges[1][1]==dst) or (edges[1][0]==src and edges[1][1]==edges[0][0] and edges[0][1]==dst)))
  world.append({'world_id':wid,'query_line':no,'gold':gold,'predicted':pred,'support_lines':ref,'support_forms_valid_path':bool(proof)})
 if world:rows.extend(world)
 return rows
def main():
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--result',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 ab=a.archive.read_bytes()
 if h(ab)!=ARCHIVE_SHA:raise RuntimeError('source archive mismatch')
 with tarfile.open(a.archive,'r:gz') as tf:raw=tf.extractfile(MEMBER).read()
 actual=independent(raw);saved=json.loads(a.result.read_text())['predictions']
 if actual!=saved:raise RuntimeError('independent predictions/proof audit mismatch')
 report={'audit':'PASS_R26_TASK18_TRAIN_MECHANICS','source_archive_sha256':h(ab),'train_member_sha256':h(raw),'worlds':len({x['world_id'] for x in actual}),'queries':len(actual),'prediction_matches':len(actual),'support_paths_valid':sum(x['support_forms_valid_path'] for x in actual),'verifier_sha256':h(Path(__file__).read_bytes())}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
