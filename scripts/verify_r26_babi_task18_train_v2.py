#!/usr/bin/env python3
"""Independent incremental transitive-closure replay for R26 train v2."""
import argparse,hashlib,json,re,tarfile
from pathlib import Path
ARCHIVE_SHA='0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898'
MEMBER='tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt'
def h(x):return hashlib.sha256(x).hexdigest()
def edge(s):
 m=re.fullmatch(r'The (.+) fits inside the (.+)\.',s)
 if m:return m.group(2),m.group(1)
 m=re.fullmatch(r'The (.+) is bigger than the (.+)\.',s)
 if m:return m.group(1),m.group(2)
 raise ValueError('unknown fact form')
def pair(s):
 m=re.fullmatch(r'Does the (.+) fit in the (.+)\?',s)
 if m:return m.group(2),m.group(1)
 m=re.fullmatch(r'Is the (.+) bigger than the (.+)\?',s)
 if m:return m.group(1),m.group(2)
 raise ValueError('unknown query form')
def order2(a,b,source,target):
 return (a[0]==source and a[1]==b[0] and b[1]==target) or (b[0]==source and b[1]==a[0] and a[1]==target)
def run(raw):
 rows=[];events=[];closure=set();edges={};world=-1
 for rawline in raw.decode().splitlines():
  m=re.match(r'^(\d+)\s+(.*)$',rawline)
  if not m:continue
  num=int(m.group(1));body=m.group(2)
  if num==1:
   if events:rows.extend(events)
   world+=1;events=[];closure=set();edges={}
  if '\t' not in body:
   u,v=edge(body);edges[num]=(u,v)
   # Add u->v and every path that can be made with the new arc.
   left={x for x,y in closure if y==u}|{u};right={y for x,y in closure if x==v}|{v}
   closure.add((u,v))
   for x in left:
    for y in right:closure.add((x,y))
   continue
  q,gold,refs=body.split('\t');src,dst=pair(q);pred='yes' if (src,dst) in closure or src==dst else 'no'
  supports=[edges.get(int(x)) for x in refs.split()];rev=(dst,src) if gold=='no' else (src,dst)
  valid=len(supports)==2 and None not in supports and order2(supports[0],supports[1],*rev)
  events.append({'world_id':world,'query_line':num,'gold':gold,'predicted':pred,'support_lines':[int(x) for x in refs.split()],'support_orientation_valid':bool(valid)})
 if events:rows.extend(events)
 return rows
def main():
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--result',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();ab=a.archive.read_bytes()
 if h(ab)!=ARCHIVE_SHA:raise RuntimeError('archive hash mismatch')
 with tarfile.open(a.archive,'r:gz') as tf:raw=tf.extractfile(MEMBER).read()
 pred=run(raw);saved=json.loads(a.result.read_text())['predictions'];exact=pred==saved
 report={'audit':'PASS_R26_PREFIX_AWARE_TRAIN_REPLAY' if exact else 'FAIL_R26_TRAIN_REPLAY','source_archive_sha256':h(ab),'source_member_sha256':h(raw),'worlds':len({x['world_id'] for x in pred}),'questions':len(pred),'prediction_rows_match':exact,'answer_mismatches':sum(x['gold']!=x['predicted'] for x in pred),'support_orientation_valid':sum(x['support_orientation_valid'] for x in pred),'verifier_sha256':h(Path(__file__).read_bytes())}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
 if not exact:raise SystemExit(1)
if __name__=='__main__':main()
