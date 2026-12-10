#!/usr/bin/env python3
"""Archive three bounded path-provenance mechanics fixtures, no timing."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_OUT=ROOT/"results/faustus_r21c_mechanics_20261207_r1"
sys.path.insert(0,str(ROOT))
from experiments.faustus_r21.run import make_graph, serial_graph
from experiments.faustus_r21c.run import method

parser=argparse.ArgumentParser();parser.add_argument("--out",default=str(DEFAULT_OUT));OUT=Path(parser.parse_args().out)
if OUT.exists():raise SystemExit(f"refusing to overwrite {OUT}")
(OUT.parent).mkdir(parents=True,exist_ok=True)
(OUT/"inputs").mkdir(parents=True)
fixtures=((71,200,2),(72,200,8),(73,200,32));manifest=[];rows=[]
for seed,nodes,degree in fixtures:
    graph,origins,properties=make_graph(seed,nodes,degree)
    raw=serial_graph(graph,origins,{"seed":seed,"nodes":nodes,"degree":degree,"properties":properties})
    rel=f"inputs/s{seed}_n{nodes}_d{degree}.json";blob=(json.dumps(raw,sort_keys=True,separators=(",",":"))+"\n").encode()
    (OUT/rel).write_bytes(blob)
    manifest.append({"path":rel,"seed":seed,"nodes":nodes,"degree":degree,"bytes":len(blob),"sha256":hashlib.sha256(blob).hexdigest()})
    row={"seed":seed,"nodes":nodes,"degree":degree,"path":rel,"input_sha256":hashlib.sha256(blob).hexdigest()}
    for name in ("M0","Mpath","Q0"):
        result=method(raw,name)
        row[f"accepted_{name}"]=result["accepted_count"];row[f"accepted_hash_{name}"]=result["accepted_sha256"]
        row[f"descriptor_{name}"]=result["descriptor_count"];row[f"descriptor_hash_{name}"]=result["descriptor_sha256"]
    rows.append(row)
(OUT/"inputs_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
(OUT/"metrics.json").write_text(json.dumps(rows,indent=2)+"\n")
cmd=[sys.executable,str(ROOT/"scripts/verify_faustus_r21c.py"),str(OUT)]
p=subprocess.run(cmd,text=True,capture_output=True)
(OUT/"verifier_stdout.json").write_text(p.stdout)
(OUT/"verifier_stderr.txt").write_text(p.stderr)
if p.returncode:raise SystemExit(f"independent verifier failed: {p.returncode}")
result={"status":"PASS_MECHANICS_ONLY","timing":"NOT_RUN","fixtures":len(rows),
        "methods":["M0","Mpath","Q0"],"first_fixture_setup_attempt":"FAIL: 128-node fixture was below witness-node capacity required by the inherited graph generator; no score or timing was produced. Corrected to 200 nodes before this archived attempt.",
        "independent_verifier_command":f"python scripts/verify_faustus_r21c.py {OUT}"}
(OUT/"mechanics.json").write_text(json.dumps(result,indent=2)+"\n")
files=[]
for path in sorted(OUT.rglob("*")):
    if path.is_file() and path.name!="SHA256SUMS":files.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(OUT)}")
(OUT/"SHA256SUMS").write_text("\n".join(files)+"\n")
print(json.dumps(result,indent=2))
