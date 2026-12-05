#!/usr/bin/env python3
"""Independent R21 verifier using direct Table-2 regex-position search."""
import argparse, hashlib, json
from collections import defaultdict, deque
from pathlib import Path
PATTERNS={
 "Elaboration":(("I",False),("D*",False),("S",False),("C",False),("D*",False)),
 "Ref":(("I",False),("D*",False)),
 "Filler":(("F",True),("S",True),("I",False),("D*",False)),
 "View":(("I",False),("D*",False),("V",False),("D*",False),("C",True)),
 "Constraint":(("I",False),("D*",False),("S",False)),
}
COLLISIONS=(("Elaboration","Elaboration","Double Elaboration"),("Elaboration","Ref","Elaboration"),("Ref","Ref","Reference Resolution"),("Constraint","View","View Application"),("Elaboration","Filler","Concretion"),("Elaboration","Filler","Relation Concretion"))
def encode(row): return (json.dumps(row,separators=(",",":"))+"\n").encode()
def expected(raw):
 graph=defaultdict(list)
 for u,l,inv,v in raw["edges"]: graph[u].append((l,inv,v))
 accepted=set()
 for marker,origin in raw["origins"].items():
  for prop,pattern in PATTERNS.items():
   q=deque([(origin,0)]); seen={(origin,0)}
   while q:
    node,pos=q.popleft()
    if pos==len(pattern): accepted.add((marker,node,prop)); continue
    label,inv=pattern[pos]
    if label=="D*":
     state=(node,pos+1)
     if state not in seen: seen.add(state); q.append(state)
     for edge,ei,target in graph.get(node,()):
      state=(target,pos)
      if (edge,ei)==("D",inv) and state not in seen: seen.add(state); q.append(state)
    else:
     for edge,ei,target in graph.get(node,()):
      state=(target,pos+1)
      if (edge,ei)==(label,inv) and state not in seen: seen.add(state); q.append(state)
 ah=hashlib.sha256()
 for row in sorted(accepted): ah.update(encode(row))
 byconcept=defaultdict(list)
 for marker,concept,prop in accepted: byconcept[concept].append((marker,prop))
 ch=hashlib.sha256(); count=0
 for concept,rows in sorted(byconcept.items()):
  byshape=defaultdict(list)
  for marker,prop in rows: byshape[prop].append(marker)
  local=set()
  for a,b,cl in COLLISIONS:
   if a==b:
    vals=sorted(byshape[a])
    for i,m1 in enumerate(vals):
     for m2 in vals[i+1:]:
      if m1!=m2: local.add((concept,*sorted((m1,m2)),cl))
   else:
    for m1 in byshape[a]:
     for m2 in byshape[b]:
      if m1!=m2: local.add((concept,*sorted((m1,m2)),cl))
  for row in sorted(local): ch.update(encode(row)); count+=1
 return len(accepted),ah.hexdigest(),count,ch.hexdigest()
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("result_dir"); ap.add_argument("--allow-partial",action="store_true"); a=ap.parse_args(); root=Path(a.result_dir)
 metrics=json.loads((root/"metrics.json").read_text()); manifest=json.loads((root/"inputs_manifest.json").read_text()); bypath={r["path"]:r for r in manifest}; errors=[]
 for row in metrics:
  inp=bypath[row["input_path"]]; p=root/inp["path"]; blob=p.read_bytes()
  if hashlib.sha256(blob).hexdigest()!=inp["sha256"]: errors.append((row["input_path"],"hash")); continue
  e=expected(json.loads(blob))
  for method in ("M","Q"):
   got=(row[f"accepted_{method}"],row[f"accepted_sha256_{method}"],row[f"candidate_{method}"],row[f"candidate_sha256_{method}"])
   if got!=e: errors.append((row["input_path"],method,got,e))
 complete=len(metrics)==len(manifest)
 status="PASS" if not errors and complete else ("PARTIAL_PASS" if not errors and a.allow_partial and len(metrics)<len(manifest) else "FAIL")
 out={"instances":len(metrics),"expected_instances":len(manifest),"independent_direct_regex_audit":status,"errors":errors[:20],"error_count":len(errors)}
 (root/"verification.json").write_text(json.dumps(out,indent=2)+"\n")
 print(json.dumps(out,indent=2)); raise SystemExit(out["independent_direct_regex_audit"] not in ("PASS","PARTIAL_PASS"))
if __name__=="__main__": main()
