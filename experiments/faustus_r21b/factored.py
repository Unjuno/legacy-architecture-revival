"""Lossless factored representation of the project Table-3 candidate pairs."""
from collections import defaultdict
from experiments.faustus_minimal.marker_states import COLLISIONS

def descriptors(records):
 byconcept=defaultdict(lambda:defaultdict(set))
 for marker,concept,shape in records: byconcept[concept][shape].add(marker)
 out=set()
 for concept,shapes in byconcept.items():
  for pair,classes in COLLISIONS.items():
   ordered=sorted(pair); left=ordered[0]; right=ordered[-1]
   a=tuple(sorted(shapes.get(left,())))
   b=a if left==right else tuple(sorted(shapes.get(right,())))
   if not a or not b: continue
   for cls in classes: out.add((concept,left,right,cls,a,b))
 return out

def expand(descriptors):
 out=set()
 for concept,left,right,cls,a,b in descriptors:
  if left==right:
   for i,m1 in enumerate(a):
    for m2 in a[i+1:]:
     if m1!=m2: out.add((concept,*sorted((m1,m2)),cls))
  else:
   for m1 in a:
    for m2 in b:
     if m1!=m2: out.add((concept,*sorted((m1,m2)),cls))
 return out

def explicit(records):
 byconcept=defaultdict(lambda:defaultdict(set))
 for marker,concept,shape in records: byconcept[concept][shape].add(marker)
 out=set()
 for concept,shapes in byconcept.items():
  for pair,classes in COLLISIONS.items():
   ordered=sorted(pair); left=ordered[0]; right=ordered[-1]
   a=shapes.get(left,set()); b=a if left==right else shapes.get(right,set())
   for m1 in a:
    for m2 in b:
     if m1==m2: continue
     for cls in classes: out.add((concept,*sorted((m1,m2)),cls))
 return out

def signature(rows):
 import hashlib,json
 h=hashlib.sha256()
 for row in sorted(rows): h.update((json.dumps(row,separators=(",",":"))+"\n").encode())
 return len(rows),h.hexdigest()
