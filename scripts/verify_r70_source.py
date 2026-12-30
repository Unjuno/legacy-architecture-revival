#!/usr/bin/env python3
"""Verify the frozen R70 source/config SHA256 bundle before data generation."""
import argparse,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--manifest',default='research/R70_SOURCE_SHA256SUMS.txt');a=p.parse_args();errors=[];checked=0
 for line_no,line in enumerate(Path(a.manifest).read_text().splitlines(),1):
  if not line.strip(): continue
  parts=line.split(maxsplit=1)
  if len(parts)!=2: errors.append(f'bad_line:{line_no}');continue
  expected,rel=parts; rel=rel.lstrip('* ');path=ROOT/rel
  if not path.is_file(): errors.append(f'missing:{rel}');continue
  actual=hashlib.sha256(path.read_bytes()).hexdigest();checked+=1
  if actual!=expected: errors.append(f'hash_mismatch:{rel}')
 out={'status':'PASS' if checked and not errors else 'FAIL','checked_files':checked,'errors':errors};print(out)
 if errors or not checked: raise SystemExit(1)
if __name__=='__main__': main()
