"""Write input-only pilot-002 graph rows after code freeze and preflight."""
from __future__ import annotations
import argparse, hashlib, json, subprocess, shutil
from pathlib import Path
import numpy as np
from experiments.r101_teacher_pilot002.mechanics import build_graph, make_program

PROGRAM_SEEDS = (404, 505, 606)
DATA_SEEDS = {404: {"fit": 40401, "development": 40402},
              505: {"fit": 50501, "development": 50502},
              606: {"fit": 60601, "development": 60602}}
CLUSTERS = 800


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def verify_freeze(path: Path):
    freeze=json.loads(path.read_text())
    if freeze.get('study_id')!='R101_TEACHER_DEPTH_PILOT_002' or freeze.get('stage')!='FROZEN_BEFORE_DATA':
        raise RuntimeError('wrong source freeze manifest')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    if freeze.get('git_commit')!=head:raise RuntimeError('source commit differs from freeze')
    if subprocess.check_output(['git','status','--porcelain'],text=True).strip():raise RuntimeError('repository must be clean before data generation')
    for item in freeze['files']:
        if not Path(item['path']).is_file() or sha256(item['path'])!=item['sha256']:
            raise RuntimeError(f"frozen source mismatch: {item['path']}")
    return freeze

def verify_review(path: Path, frozen_commit: str):
    review=json.loads(path.read_text())
    required={"study_id":"R101_TEACHER_DEPTH_PILOT_002",
              "reviewed_commit":frozen_commit,
              "decision":"PASS_NO_BLOCKING_FINDINGS",
              "scope":"R101_PILOT002_SOURCE_ONLY",
              "blocking_findings_resolved":True}
    if any(review.get(k)!=v for k,v in required.items()):
        raise RuntimeError("independent source-review attestation does not pass or bind frozen commit")
    if not str(review.get("reviewer","")).strip():raise RuntimeError("reviewer identity is required")
    if not str(review.get("reviewed_at","")).strip():raise RuntimeError("review timestamp is required")
    if not str(review.get("review_url","")).startswith("https://github.com/"):
        raise RuntimeError("GitHub source-review reference is required")
    return review

def generate(out: Path, freeze_path: Path, review_path: Path):
    freeze=verify_freeze(freeze_path)
    review=verify_review(review_path,freeze['git_commit'])
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"refusing to overwrite nonempty {out}")
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(freeze_path,out/'code_freeze.json')
    shutil.copyfile(review_path,out/'source_review_attestation.json')
    programs, splits = [], []
    for pseed in PROGRAM_SEEDS:
        pdir = out / f"program_{pseed}"; pdir.mkdir()
        program = make_program(pseed)
        program_path = pdir / "program.json"
        program_path.write_text(json.dumps(program, sort_keys=True, indent=2) + "\n")
        programs.append({"seed": pseed, "path": str(program_path.relative_to(out)),
                         "sha256": sha256(program_path)})
        for split in ("fit", "development"):
            data_seed = DATA_SEEDS[pseed][split]
            rng = np.random.Generator(np.random.PCG64(data_seed))
            input_path, meta_path = pdir / f"{split}_inputs.jsonl", pdir / f"{split}_audit.jsonl"
            with input_path.open("x") as fi, meta_path.open("x") as fm:
                for index in range(CLUSTERS):
                    graph, meta = build_graph(program, rng)
                    graph_id = f"p{pseed}_{split}_{index:05d}"
                    fi.write(json.dumps({"graph_id": graph_id, **graph}, sort_keys=True,
                                        separators=(",", ":")) + "\n")
                    fm.write(json.dumps({"graph_id": graph_id, "split": split,
                                         "program_seed": pseed, "index": index, **meta},
                                        sort_keys=True, separators=(",", ":")) + "\n")
            splits.append({"program_seed": pseed, "split": split,
                           "data_seed": data_seed, "clusters": CLUSTERS,
                           "inputs": str(input_path.relative_to(out)),
                           "inputs_sha256": sha256(input_path),
                           "audit": str(meta_path.relative_to(out)),
                           "audit_sha256": sha256(meta_path)})
    manifest = {"study_id": "R101_TEACHER_DEPTH_PILOT_002", "stage": "INPUT_ONLY_PRE_LABEL",
                "source_commit": freeze['git_commit'], "source_freeze_sha256": sha256(freeze_path),
                "source_review_attestation_sha256":sha256(out/'source_review_attestation.json'),
                "source_review_decision":review['decision'],
                "programs": programs, "splits": splits, "labels_generated": False}
    (out / "input_manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True);ap.add_argument('--freeze',required=True)
    ap.add_argument('--review-attestation',required=True,
                    help='JSON review decision bound to the exact frozen source commit')
    args=ap.parse_args();generate(Path(args.out),Path(args.freeze),Path(args.review_attestation))

if __name__ == "__main__":
    main()
