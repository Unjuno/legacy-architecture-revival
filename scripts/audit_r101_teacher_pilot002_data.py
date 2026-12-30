#!/usr/bin/env python3
"""Independent pre-label and full target/depth audit for pilot 002."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import subprocess
import numpy as np
from scripts.audit_r101_teacher_pilot002_mechanics import audit_graph, audit_seeded_graph, closure

STRATA=tuple((h,d) for h,mx in zip(range(4,8),(1,2,3,4)) for d in range(1,mx+1))

DATA_SEEDS = {404: {"fit": 40401, "development": 40402},
              505: {"fit": 50501, "development": 50502},
              606: {"fit": 60601, "development": 60602}}


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def rows(path):
    with Path(path).open() as f:
        for line in f:
            if line.strip(): yield json.loads(line)


def replay_label_queries(edges, metadata, program, graph_id, rng):
    """Independently reconstruct the frozen per-graph label draw sequence."""
    closure_map=closure(edges,program)
    queries=[];targets=[];strata=[];used_negative={h:set() for h in range(4,8)}
    for head,depth in STRATA:
        src,dst=map(int,metadata['endpoints'][f'{head}:{depth}'])
        domain=[(s,t) for s in range(64) for t in range(64)
                if s!=t and (s,head,t) not in closure_map and (s,t) not in used_negative[head]]
        if not domain:raise ValueError(f'negative domain empty for {graph_id}/{head}/{depth}')
        neg=domain[int(rng.integers(0,len(domain)))];used_negative[head].add(neg)
        queries.extend([{'source':src,'relation':head,'target':dst,'positive':True,'stratum':[head,depth]},
                        {'source':neg[0],'relation':head,'target':neg[1],'positive':False,'stratum':[head,depth]}])
    rng.shuffle(queries)
    for qi,q in enumerate(queries):
        qid=f'q{qi:02d}';targets.append({'query_id':qid,'answer':bool(q.pop('positive'))})
        strata.append({'query_id':qid,'stratum':q.pop('stratum')});queries[qi]={'query_id':qid,**q}
    return ({'graph_id':graph_id,'nodes':64,'edges':edges,'queries':queries},
            {'graph_id':graph_id,'targets':targets},{'graph_id':graph_id,'strata':strata})


def audit_inputs(root: Path):
    mp = root / "input_manifest.json"; manifest = json.loads(mp.read_text())
    if manifest.get("study_id") != "R101_TEACHER_DEPTH_PILOT_002" or manifest.get("stage") != "INPUT_ONLY_PRE_LABEL":
        raise ValueError("wrong study/stage")
    if manifest.get("labels_generated") is not False or (root / "label_manifest.json").exists():
        raise ValueError("input audit must run before labels")
    freeze_path=root/'code_freeze.json';freeze=json.loads(freeze_path.read_text())
    if sha(freeze_path)!=manifest.get('source_freeze_sha256') or freeze.get('git_commit')!=manifest.get('source_commit'):
        raise ValueError('source freeze provenance mismatch')
    review_path=root/'source_review_attestation.json'
    if (not review_path.is_file() or sha(review_path)!=manifest.get('source_review_attestation_sha256')
            or manifest.get('source_review_decision')!='PASS_NO_BLOCKING_FINDINGS'):
        raise ValueError('independent source-review attestation missing or hash mismatch')
    review=json.loads(review_path.read_text())
    expected_review={'study_id':'R101_TEACHER_DEPTH_PILOT_002',
                     'reviewed_commit':freeze.get('git_commit'),
                     'decision':'PASS_NO_BLOCKING_FINDINGS',
                     'scope':'R101_PILOT002_SOURCE_ONLY',
                     'blocking_findings_resolved':True}
    if any(review.get(k)!=v for k,v in expected_review.items()):
        raise ValueError('source-review attestation does not pass or bind frozen commit')
    if not str(review.get('reviewer','')).strip() or not str(review.get('reviewed_at','')).strip():
        raise ValueError('source-review identity/timestamp missing')
    if not str(review.get('review_url','')).startswith('https://github.com/'):
        raise ValueError('source-review reference is not a GitHub URL')
    if subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()!=freeze.get('git_commit'):
        raise ValueError('source commit does not match freeze')
    for file_row in freeze['files']:
        if not Path(file_row['path']).is_file() or sha(Path(file_row['path']))!=file_row['sha256']:
            raise ValueError(f"frozen source hash mismatch: {file_row['path']}")
    if len(manifest.get("programs", [])) != 3 or len(manifest.get("splits", [])) != 6:
        raise ValueError("program/split coverage mismatch")
    if {int(x['seed']) for x in manifest['programs']}!={404,505,606}:
        raise ValueError('program seed coverage mismatch')
    if {(int(x['program_seed']),x['split']) for x in manifest['splits']} != {
        (p,s) for p in (404,505,606) for s in ('fit','development')}:
        raise ValueError('split identity coverage mismatch')
    seen = {"fit": set(), "development": set()}; detail = []
    for pe in manifest["programs"]:
        ppath = root / pe["path"]
        if sha(ppath) != pe["sha256"]: raise ValueError("program hash mismatch")
        program = json.loads(ppath.read_text()); ps = int(pe["seed"])
        if ps not in DATA_SEEDS or int(program["program_seed"]) != ps: raise ValueError("program seed mismatch")
        rules=program.get('rules',[])
        if len(rules)!=4 or [int(r['head']) for r in rules]!=[4,5,6,7]:
            raise ValueError('rule table must contain D0..D3 in order')
        bodies=[tuple(map(int,r['body'])) for r in rules]
        if len(set(bodies))!=4 or any(len(body)!=2 or any(x not in range(8) for x in body) for body in bodies):
            raise ValueError('malformed or duplicate rule body')
        if any(x not in range(4) for x in bodies[0]) or bodies[0][0]==bodies[0][1]:
            raise ValueError('D0 must combine an ordered distinct pair of base relations')
        for head,body in zip(range(5,8),bodies[1:]):
            if body.count(head-1)!=1 or sum(x in range(4) for x in body)!=1:
                raise ValueError('later rule must combine prior derived relation and one base relation')
        # Recreate the seed-driven rule draw independently and require exact equality.
        import numpy as np
        prng=np.random.Generator(np.random.PCG64(ps))
        order=[int(x) for x in prng.permutation(np.arange(4))]
        pairs=[(a,b) for a in order for b in order if a!=b]
        first=pairs[int(prng.integers(0,12))]
        expected=[(first,4)]
        for head,prior in ((5,4),(6,5),(7,6)):
            base=int(prng.choice(np.arange(4)))
            body=(prior,base) if int(prng.integers(0,2))==0 else (base,prior)
            expected.append((body,head))
        if [(tuple(map(int,r['body'])),int(r['head'])) for r in rules]!=expected:
            raise ValueError('program table does not reproduce from registered seed')
        for se in [x for x in manifest["splits"] if int(x["program_seed"]) == ps]:
            split = se["split"]
            if se["data_seed"] != DATA_SEEDS[ps][split] or se["clusters"] != 800:
                raise ValueError("split seed/size mismatch")
            ip, ap = root / se["inputs"], root / se["audit"]
            if sha(ip) != se["inputs_sha256"] or sha(ap) != se["audit_sha256"]:
                raise ValueError("input or audit file hash mismatch")
            inp, meta = list(rows(ip)), list(rows(ap))
            byid = {x["graph_id"]: x for x in meta}
            if len(inp) != 800 or len(meta) != 800 or len(byid) != 800:
                raise ValueError("graph coverage mismatch")
            graph_rng=np.random.Generator(np.random.PCG64(int(se['data_seed'])))
            for i, g in enumerate(inp):
                gid = f"p{ps}_{split}_{i:05d}"
                if g["graph_id"] != gid or set(g) != {"graph_id", "nodes", "edges"}:
                    raise ValueError("graph ID/schema mismatch")
                m = byid.get(gid)
                if m is None or m["split"] != split or m["index"] != i or m["program_seed"] != ps:
                    raise ValueError("metadata provenance mismatch")
                audit_graph(g, m, program)
                audit_seeded_graph(g,m,program,rng=graph_rng)
                if gid in seen[split]: raise ValueError("duplicate graph ID within split")
                seen[split].add(gid)
            detail.append({"program_seed": ps, "split": split, "clusters": len(inp), "status": "PASS"})
    if seen["fit"] & seen["development"]: raise ValueError("fit/dev graph IDs overlap")
    return {"status": "PASS", "errors": [], "input_manifest_sha256": sha(mp), "splits": detail}


def audit_labels(root: Path, preaudit_path: Path):
    pre = json.loads(preaudit_path.read_text()); mp = root / "input_manifest.json"
    lm = root / "label_manifest.json"; labels = json.loads(lm.read_text())
    manifest=json.loads(mp.read_text())
    freeze_path=root/'code_freeze.json';freeze=json.loads(freeze_path.read_text())
    if (sha(freeze_path)!=manifest.get('source_freeze_sha256')
            or freeze.get('git_commit')!=manifest.get('source_commit')):
        raise ValueError('current code freeze/input manifest mismatch before label audit')
    review_path=root/'source_review_attestation.json'
    if (not review_path.is_file() or sha(review_path)!=manifest.get('source_review_attestation_sha256')
            or manifest.get('source_review_decision')!='PASS_NO_BLOCKING_FINDINGS'):
        raise ValueError('source-review attestation changed before label audit')
    review=json.loads(review_path.read_text())
    expected_review={'study_id':'R101_TEACHER_DEPTH_PILOT_002','reviewed_commit':freeze.get('git_commit'),
                     'decision':'PASS_NO_BLOCKING_FINDINGS','scope':'R101_PILOT002_SOURCE_ONLY',
                     'blocking_findings_resolved':True}
    if any(review.get(k)!=v for k,v in expected_review.items()):
        raise ValueError('source-review attestation does not bind frozen commit before label audit')
    if not str(review.get('reviewer','')).strip() or not str(review.get('reviewed_at','')).strip():
        raise ValueError('source-review identity/timestamp missing before label audit')
    if not str(review.get('review_url','')).startswith('https://github.com/'):
        raise ValueError('source-review URL missing before label audit')
    for file_row in freeze['files']:
        path=Path(file_row['path'])
        if not path.is_file() or sha(path)!=file_row['sha256']:
            raise ValueError(f"frozen source hash mismatch before label audit: {file_row['path']}")
    if pre.get("status") != "PASS" or pre.get("errors") or pre.get("input_manifest_sha256") != sha(mp):
        raise ValueError("independent pre-label audit mismatch")
    if labels.get("stage") != "LABELED_AFTER_INPUT_AUDIT" or labels.get("input_manifest_sha256") != sha(mp):
        raise ValueError("label manifest stage/hash mismatch")
    if labels.get('input_audit_sha256')!=sha(preaudit_path):raise ValueError('label manifest is not bound to the prelabel report')
    if {(int(x['program_seed']),x['split']) for x in labels.get('splits',[])} != {
        (p,s) for p in (404,505,606) for s in ('fit','development')}:
        raise ValueError('label split coverage mismatch')
    detail=[]
    for pe in manifest["programs"]:
        ps=int(pe["seed"]); program=json.loads((root/pe["path"]).read_text())
        for split in ("fit","development"):
            le=next(x for x in labels["splits"] if x["program_seed"]==ps and x["split"]==split)
            input_manifest=json.loads(mp.read_text())
            entry=next(x for x in input_manifest['splits'] if int(x['program_seed'])==ps and x['split']==split)
            metadata={x['graph_id']:x for x in rows(root/entry['audit'])}
            input_rows=list(rows(root/entry['inputs']))
            files={k:list(rows(root/v["path"])) for k,v in le["files"].items()}
            for k,v in le["files"].items():
                if sha(root/v["path"])!=v["sha256"]: raise ValueError("label file hash mismatch")
            requests={r["graph_id"]:r for r in files["requests"]}
            targets={r["graph_id"]:r for r in files["targets"]}
            strata={r["graph_id"]:r for r in files["query_audit"]}
            if not (len(requests)==len(targets)==len(strata)==800) or set(requests)!=set(targets) or set(requests)!=set(strata):
                raise ValueError("label file graph coverage mismatch")
            label_rng=np.random.Generator(np.random.PCG64(int(entry['data_seed'])+1_000_000))
            for original in input_rows:
                gid=original['graph_id'];req=requests[gid]
                if len(req["queries"])!=20: raise ValueError("query count mismatch")
                tmap={x["query_id"]:bool(x["answer"]) for x in targets[gid]["targets"]}
                smap={x["query_id"]:tuple(x["stratum"]) for x in strata[gid]["strata"]}
                qmap={q["query_id"]:q for q in req["queries"]}
                if set(qmap)!=set(tmap) or set(qmap)!=set(smap) or len(qmap)!=20:
                    raise ValueError("query/target/audit ID mismatch")
                if set(qmap)!={f'q{i:02d}' for i in range(20)}:
                    raise ValueError('opaque query ID set mismatch')
                if req['nodes']!=64 or req['edges']!=original['edges']:
                    raise ValueError('labeled request changed the audited input graph')
                expected_request,expected_targets,expected_strata=replay_label_queries(
                    original['edges'],metadata[gid],program,gid,label_rng)
                if req!=expected_request:raise ValueError(f'label request differs from frozen PCG64 stream for {gid}')
                if targets[gid]!=expected_targets:
                    raise ValueError(f'label targets/order differ from frozen PCG64 stream for {gid}')
                if strata[gid]!=expected_strata:
                    raise ValueError(f'query audit/order differs from frozen PCG64 stream for {gid}')
                # Recompute closure with the independent auditor implementation
                # before adjudicating each saved query target. Keep this local to
                # the graph so no labeler-side closure state can leak across rows.
                closure_map=closure(original['edges'],program)
                observed={cell:[] for cell in STRATA}; negs={h:set() for h in range(4,8)}
                for qid,q in qmap.items():
                    head=int(q["relation"]); src=int(q["source"]); dst=int(q["target"])
                    if src not in range(64) or dst not in range(64) or src==dst:
                        raise ValueError('query endpoints outside non-self domain')
                    cell=smap[qid]
                    if cell not in STRATA or head!=cell[0]: raise ValueError("query stratum/head mismatch")
                    answer=tmap[qid]; depth=closure_map.get((src,head,dst))
                    if answer and depth!=cell[1]: raise ValueError("positive target/depth mismatch")
                    if answer and [src,dst]!=metadata[gid]['endpoints'][f'{head}:{cell[1]}']:
                        raise ValueError("positive query differs from registered witness endpoint")
                    if not answer and depth is not None: raise ValueError("negative target is derivable")
                    if not answer:
                        if (src,dst) in negs[head]: raise ValueError("negative pair repeated within head")
                        negs[head].add((src,dst))
                    observed[cell].append(answer)
                if any(sorted(v)!=[False,True] for v in observed.values()):
                    raise ValueError("stratum does not contain exactly one positive and negative")
            detail.append({"program_seed":ps,"split":split,"clusters":len(requests),"status":"PASS"})
    return {"status":"PASS","errors":[],"input_manifest_sha256":sha(mp),
            "label_manifest_sha256":sha(lm),"splits":detail}


def main():
    ap=argparse.ArgumentParser();ap.add_argument("data_root");ap.add_argument("--stage",choices=("inputs","labels"),required=True);ap.add_argument("--preaudit")
    ap.add_argument("--out",required=True);a=ap.parse_args();root=Path(a.data_root)
    report=audit_inputs(root) if a.stage=="inputs" else audit_labels(root,Path(a.preaudit))
    Path(a.out).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"status":report["status"],"stage":a.stage},sort_keys=True))

if __name__=="__main__":main()
