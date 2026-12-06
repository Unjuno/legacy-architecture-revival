#!/usr/bin/env python3
"""Exhaustively audit lossless descriptor expansion on small marker sets."""
from itertools import product
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_r21b.factored import descriptors,expand,explicit
SHAPES=("Elaboration","Ref","Filler","View","Constraint")
IDS=("m0","m1","m2")
def main():
 subsets=[tuple(IDS[i] for i in range(3) if mask&(1<<i)) for mask in range(8)]
 cases=0
 for assignment in product(subsets,repeat=len(SHAPES)):
  rows={(m,"c",shape) for shape,markers in zip(SHAPES,assignment) for m in markers}
  d=descriptors(rows); got=expand(d); want=explicit(rows)
  assert got==want,(assignment,got^want)
  cases+=1
 # Duplicate input records must be idempotent.
 base={("m0","c","Elaboration"),("m1","c","Ref"),("m1","c","Ref")}
 assert descriptors(base)==descriptors(set(base))
 print(f"PASS: {cases} exhaustive shape-set assignments and duplicate-ID idempotence")
if __name__=="__main__": main()
