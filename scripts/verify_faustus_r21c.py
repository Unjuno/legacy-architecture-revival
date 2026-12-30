#!/usr/bin/env python3
"""Independent Table-2 replay for R21c accepted sets and factored descriptors."""
import argparse, hashlib, json
from collections import defaultdict, deque
from pathlib import Path

PATTERNS={"Elaboration":(("I",False),("D*",False),("S",False),("C",False),("D*",False)),
"Ref":(("I",False),("D*",False)),"Filler":(("F",True),("S",True),("I",False),("D*",False)),
"View":(("I",False),("D*",False),("V",False),("D*",False),("C",True)),
"Constraint":(("I",False),("D*",False),("S",False))}
RULES=(("Elaboration","Elaboration","Double Elaboration"),("Elaboration","Ref","Elaboration"),
("Ref","Ref","Reference Resolution"),("Constraint","View","View Application"),
("Elaboration","Filler","Concretion"),("Elaboration","Filler","Relation Concretion"))

def sig(rows):
    h=hashlib.sha256()
    for row in sorted(rows):h.update((json.dumps(row,separators=(",",":"))+"\n").encode())
    return len(rows),h.hexdigest()

def replay(raw):
    graph=defaultdict(list)
    for u,label,inverse,v in raw["edges"]:graph[u].append((label,inverse,v))
    accepted=set()
    for marker,origin in raw["origins"].items():
        for prop,pattern in PATTERNS.items():
            q=deque([(origin,0)]);seen={(origin,0)}
            while q:
                node,pos=q.popleft()
                if pos==len(pattern):accepted.add((marker,node,prop));continue
                label,inverse=pattern[pos]
                if label=="D*":
                    z=(node,pos+1)
                    if z not in seen:seen.add(z);q.append(z)
                    for edge,ei,target in graph.get(node,()):
                        z=(target,pos)
                        if (edge,ei)==("D",inverse) and z not in seen:seen.add(z);q.append(z)
                else:
                    for edge,ei,target in graph.get(node,()):
                        z=(target,pos+1)
                        if (edge,ei)==(label,inverse) and z not in seen:seen.add(z);q.append(z)
    grouped=defaultdict(lambda:defaultdict(set))
    for marker,node,prop in accepted:grouped[node][prop].add(marker)
    descriptors=set()
    for node,shapes in grouped.items():
        for left0,right0,kind in RULES:
            left,right=sorted((left0,right0));a=tuple(sorted(shapes.get(left,set())))
            b=a if left==right else tuple(sorted(shapes.get(right,set())))
            if a and b:descriptors.add((node,left,right,kind,a,b))
    return sig(accepted),sig(descriptors)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("result_dir");args=ap.parse_args();root=Path(args.result_dir)
    rows=json.loads((root/"metrics.json").read_text());manifest=json.loads((root/"inputs_manifest.json").read_text())
    inputs={x["path"]:x for x in manifest};errors=[]
    for row in rows:
        item=inputs[row["path"]];blob=(root/item["path"]).read_bytes()
        if hashlib.sha256(blob).hexdigest()!=item["sha256"]:errors.append((row["path"],"input hash"));continue
        expected_a,expected_d=replay(json.loads(blob))
        for method in ("M0","Mpath","Q0"):
            a=(row[f"accepted_{method}"],row[f"accepted_hash_{method}"])
            d=(row[f"descriptor_{method}"],row[f"descriptor_hash_{method}"])
            if a!=expected_a:errors.append((row["path"],method,"accepted",a,expected_a))
            if d!=expected_d:errors.append((row["path"],method,"descriptor",d,expected_d))
    status="PASS" if len(rows)==len(manifest) and not errors else ("FAIL" if errors else "INCOMPLETE")
    result={"instances":len(rows),"expected_instances":len(manifest),"independent_audit":status,
            "errors":errors[:20],"error_count":len(errors)}
    (root/"verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2));raise SystemExit(status!="PASS")

if __name__=="__main__":main()
