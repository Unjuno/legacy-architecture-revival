#!/usr/bin/env python3
"""Re-audit a compressed R104 fit corpus and record child CPU/max-RSS."""
from __future__ import annotations
import argparse, gzip, hashlib, json, os, platform, resource, subprocess, sys, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument('--gzip-fit',type=Path,required=True)
    ap.add_argument('--report',type=Path,required=True)
    a=ap.parse_args()
    a.gzip_fit=a.gzip_fit.resolve()
    a.report=a.report.resolve()
    with tempfile.NamedTemporaryFile(prefix='r104_fit_',suffix='.jsonl',delete=False) as f:
        temp=Path(f.name)
    try:
        with gzip.open(a.gzip_fit,'rb') as src, temp.open('wb') as dst:
            while block:=src.read(1<<20): dst.write(block)
        before=resource.getrusage(resource.RUSAGE_CHILDREN)
        start=time.perf_counter()
        proc=subprocess.run([sys.executable,str(ROOT/'scripts/verify_r104_fit_generation.py'),'--fit',str(temp)],capture_output=True,text=True)
        wall=time.perf_counter()-start
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        a.report.parent.mkdir(parents=True,exist_ok=True)
        audit_path=a.report.with_name('independent_audit_resource_replay.json')
        audit_path.write_text(proc.stdout)
        report={
          'status':'PASS_PROFILED_FULL_FIT_AUDIT' if proc.returncode==0 else 'FAIL_PROFILED_FULL_FIT_AUDIT',
          'returncode':proc.returncode,'fit_gzip_sha256':sha(a.gzip_fit),'decompressed_fit_sha256':sha(temp),
          'audit_stdout_sha256':hashlib.sha256(proc.stdout.encode()).hexdigest(),
          'verifier_sha256':sha(ROOT/'scripts/verify_r104_fit_generation.py'),
          'wall_seconds':wall,'child_user_cpu_seconds':after.ru_utime-before.ru_utime,
          'child_system_cpu_seconds':after.ru_stime-before.ru_stime,'child_process_peak_rss_kib':after.ru_maxrss,
          'rss_units':'KiB on Linux','platform':platform.platform(),'audit_report':str(audit_path.relative_to(ROOT)),
          'stderr':proc.stderr.strip(),
        }
        a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
        print(json.dumps(report,indent=2,sort_keys=True))
        if proc.returncode: raise SystemExit(proc.returncode)
    finally:
        temp.unlink(missing_ok=True)
if __name__=='__main__':main()
