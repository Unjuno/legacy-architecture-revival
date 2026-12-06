#!/usr/bin/env python3
"""Finalize immutable run-file checksums after recording failed audit attempts."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output if a.output.is_absolute() else ROOT/a.output
 manifest=json.loads((out/"run_manifest.json").read_text())
 for rel,digest in manifest["code_sha256"].items():
  if sha((ROOT/rel).read_bytes())!=digest:raise SystemExit(f"run-code hash mismatch: {rel}")
 include=[]
 for x in sorted(p for p in out.rglob("*") if p.is_file() and p.name not in {"SHA256SUMS","independent_verification.json","independent_verification_r2.json","independent_verification_r3.json"}):include.append(f"{sha(x.read_bytes())}  {x.relative_to(ROOT).as_posix()}")
 path=out/"SHA256SUMS";candidate="\n".join(include)+"\n"
 if path.exists() and path.read_text()==candidate:raise SystemExit("archive manifest already current; preserve it")
 path.write_text(candidate);print(json.dumps({"files_checksummed":len(include),"audit_outputs_excluded":True,"manifest":"SHA256SUMS"}))
if __name__=="__main__":main()
