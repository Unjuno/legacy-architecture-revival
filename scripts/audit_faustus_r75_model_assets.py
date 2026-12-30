#!/usr/bin/env python3
"""Fetch and verify the already-pinned, public R75 MiniLM artifacts."""
import argparse
import hashlib
import json
import os
import platform
import sys
import urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"experiments/r18_minilm_h1/model_manifest_v1.json"

def digest(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1<<20),b""):h.update(chunk)
    return h.hexdigest()

def acquire(model_dir: Path) -> dict:
    manifest=json.loads(MANIFEST.read_text());revision=manifest["immutable_revision"]
    model_id=manifest["model_id"];rows=[]
    for asset in manifest["artifacts"]:
        rel=asset["path"];target=model_dir/rel
        if target.exists():
            if not target.is_file():raise ValueError(f"asset path exists but is not a file: {target}")
            actual_size=target.stat().st_size;actual_sha=digest(target);source="existing"
        else:
            partial=target.with_name(target.name+".part")
            if partial.exists():raise FileExistsError(f"preserving pre-existing partial download: {partial}")
            target.parent.mkdir(parents=True,exist_ok=True)
            url=f"https://huggingface.co/{model_id}/resolve/{revision}/{rel}"
            request=urllib.request.Request(url,headers={"User-Agent":"legacy-architecture-revival/1.0"})
            with urllib.request.urlopen(request,timeout=120) as response, partial.open("xb") as out:
                while True:
                    chunk=response.read(1<<20)
                    if not chunk:break
                    out.write(chunk)
            actual_size=partial.stat().st_size;actual_sha=digest(partial);source=url
            if actual_size!=asset["size_bytes"] or actual_sha!=asset["sha256"]:
                raise ValueError(f"pinned artifact mismatch; partial preserved at {partial}")
            os.replace(partial,target)
        ok=(actual_size==asset["size_bytes"] and actual_sha==asset["sha256"])
        rows.append({"path":rel,"source":source,"expected_bytes":asset["size_bytes"],
                     "actual_bytes":actual_size,"expected_sha256":asset["sha256"],
                     "actual_sha256":actual_sha,"status":"PASS" if ok else "FAIL"})
        if not ok:raise ValueError(f"pinned artifact mismatch: {target}")
    return {"status":"PASS_ALL_PINNED_ASSETS","model_id":model_id,"revision":revision,
            "license":manifest["license"],"manifest_sha256":digest(MANIFEST),
            "python":sys.version,"platform":platform.platform(),
            "assets":rows,"runtime_or_model_inference_performed":False}

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--model-dir",type=Path,required=True)
    ap.add_argument("--report",type=Path,required=True);args=ap.parse_args()
    report=args.report.resolve()
    if report.exists():raise FileExistsError(f"refusing to overwrite report: {report}")
    result=acquire(args.model_dir.resolve());report.parent.mkdir(parents=True,exist_ok=True)
    report.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=="__main__":main()
