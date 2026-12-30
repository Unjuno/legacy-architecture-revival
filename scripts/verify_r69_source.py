#!/usr/bin/env python3
"""Verify R69 frozen source/config hashes."""
import argparse,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--manifest',default=str(ROOT/'research/R69_SOURCE_SHA256SUMS.txt'));a=ap.parse_args();errs=[]
 for line in Path(a.manifest).read_text().splitlines():
  if not line.strip():continue
  want,rel=line.split('  ',1);path=ROOT/rel
  got=sha(path) if path.is_file() else 'MISSING'
  if got!=want:errs.append({'path':rel,'expected':want,'actual':got})
 print({'study_id':'R69','files_checked':sum(bool(x.strip()) for x in Path(a.manifest).read_text().splitlines()),'status':'PASS' if not errs else 'FAIL','errors':errs})
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
