#!/usr/bin/env python3
"""Independent R21b audit: direct regex search plus factored descriptor replay."""
import argparse,hashlib,json,sys
from collections import defaultdict,deque
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
PATTERNS={"Elaboration":(("I",False),("D*",False),("S",False),("C",False),("D*",False)),"Ref":(("I",False),("D*",False)),"Filler":(("F",True),("S",True),("I",False),("D*",False)),"View":(("I",False),("D*",False),("V",False),("D*",False),("C",True)),"Constraint":(("I",False),("D*",False),("S",False))}
RULES=(("Elaboration","Elaboration","Double Elaboration"),("Elaboration","Ref","Elaboration"),("Ref","Ref","Reference Resolution"),("Constraint","View","View Application"),("Elaboration","Filler","Concretion"),("Elaboration","Filler","Relation Concretion"))
def sig(rows):
 h=hashlib.sha256()
 for r in sorted(rows):h.update((json.dumps(r,separators=(",",":"))+"\n").encode())
 return len(rows),h.hexdigest()
def replay(raw):
 graph=defaultdict(list)
 for u,l,i,v in raw["edges"]:graph[u].append((l,i,v))
 accepted=set()
 for marker,origin in raw["origins"].items():
  for prop,pat in PATTERNS.items():
   q=deque([(origin,0)]);seen={(origin,0)}
   while q:
    node,pos=q.popleft()
    if pos==len(pat):accepted.add((marker,node,prop));continue
    label,inv=pat[pos]
    if label=="D*":
     z=(node,pos+1)
     if z not in seen:seen.add(z);q.append(z)
     for edge,ei,target in graph.get(node,()):
      z=(target,pos)
      if (edge,ei)==("D",inv) and z not in seen:seen.add(z);q.append(z)
    else:
     for edge,ei,target in graph.get(node,()):
      z=(target,pos+1)
      if (edge,ei)==(label,inv) and z not in seen:seen.add(z);q.append(z)
 groups=defaultdict(lambda:defaultdict(set))
 for marker,concept,prop in accepted:groups[concept][prop].add(marker)
 desc=set()
 for concept,shapes in groups.items():
  for left0,right0,cl in RULES:
   left=min(left0,right0);right=max(left0,right0);a=tuple(sorted(shapes.get(left,set())));b=a if left==right else tuple(sorted(shapes.get(right,set())))
   if a and b:desc.add((concept,left,right,cl,a,b))
 return sig(accepted),sig(desc)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("result_dir");a=ap.parse_args();root=Path(a.result_dir);metrics=json.loads((root/"metrics.json").read_text());ins=json.loads((root/"inputs_manifest.json").read_text());by={r["path"]:r for r in ins};errors=[]
 for row in metrics:
  inp=by[row["path"]];blob=(root/inp["path"]).read_bytes()
  if hashlib.sha256(blob).hexdigest()!=inp["sha256"]:errors.append((row["path"],"input hash"));continue
  accepted,desc=replay(json.loads(blob))
  for method in ("M","Q"):
   got_a=(row[f"accepted_{method}"],row[f"accepted_hash_{method}"]);got_d=(row[f"descriptor_{method}"],row[f"descriptor_hash_{method}"])
   if got_a!=accepted:errors.append((row["path"],method,"accepted",got_a,accepted))
   if got_d!=desc:errors.append((row["path"],method,"descriptor",got_d,desc))
 status="PASS" if len(metrics)==len(ins) and not errors else ("FAIL" if errors else "INCOMPLETE")
 out={"instances":len(metrics),"expected_instances":len(ins),"independent_audit":status,"errors":errors[:20],"error_count":len(errors)};(root/"verification.json").write_text(json.dumps(out,indent=2)+"\n");print(json.dumps(out,indent=2));raise SystemExit(status!="PASS")
if __name__=="__main__":main()
