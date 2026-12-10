#!/usr/bin/env python3
"""Data-free schema audit and conservative CPU microprofile for pilot 002."""
from __future__ import annotations
import argparse, json, os, platform, resource, subprocess, sys, time, hashlib
from pathlib import Path
import numpy as np
import torch
from experiments.r101_teacher_pilot002.mechanics import STRATA, build_graph, closure_depth, make_program, probe_graph
from experiments.r101_teacher_pilot002.model import QueryRelationalTeacher, collate
from scripts.audit_r101_teacher_pilot002_mechanics import audit_graph, audit_seeded_graph


def schema_smoke():
    rows = []
    data_seeds={404:40401,505:50501,606:60601}
    for seed in (404, 505, 606):
        program = make_program(seed)
        rules = {tuple(map(int, r["body"])): int(r["head"]) for r in program["rules"]}
        graph_seed=data_seeds[seed]
        graph_rng=np.random.Generator(np.random.PCG64(graph_seed))
        audit_rng=np.random.Generator(np.random.PCG64(graph_seed))
        graph, meta = None, None
        for _ in range(3):
            graph,meta=build_graph(program,graph_rng)
            audit_graph(graph,meta,program)
            audit_seeded_graph(graph,meta,program,rng=audit_rng)
        depths = closure_depth(graph["edges"], rules)
        for head, depth in STRATA:
            src, dst = meta["endpoints"][f"{head}:{depth}"]
            assert depths.get((src, head, dst)) == depth
        probe_cases = 0
        for a in range(8):
            for b in range(8):
                probe_seed=700000+1000*seed+8*a+b
                probe, (src, dst), probe_meta = probe_graph(program, (a, b), probe_seed)
                audit_graph(probe, probe_meta, program, probe=True)
                audit_seeded_graph(probe,probe_meta,program,probe_seed,probe_pair=(a,b))
                got = closure_depth(probe["edges"], rules)
                expected_head = next((int(r["head"]) for r in program["rules"]
                                      if tuple(map(int, r["body"])) == (a, b)), None)
                observed = [int(got.get((src, head, dst), 10**9) < 999) for head in range(4, 8)]
                expected = [int(head == expected_head) for head in range(4, 8)]
                if observed != expected:
                    raise AssertionError(f"probe output mismatch for {seed}/{a}/{b}: {observed} != {expected}")
                probe_cases += 1
        rows.append({"program_seed": seed, "strata": len(STRATA), "graph_edges": len(graph["edges"]),
                     "probe_pairs_audited": probe_cases, "status": "PASS"})
    return rows


def cpu_profile():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    program = make_program(404)
    graph, _ = build_graph(program, np.random.Generator(np.random.PCG64(990404)))
    graphs = [graph] * 8
    queries = []
    for gi in range(8):
        for j in range(20):
            h, d = STRATA[j // 2]
            queries.append((gi, (j % 5), h, (j % 5) + 10))
    # Independent, deliberately unoptimized reference to certify collate equivalence.
    nx=[];es=[];er=[];et=[];qs=[];qt=[];qh=[];offset=0
    for gi,src,head,dst in queries:
        edges=[tuple(map(int,e)) for e in graphs[gi]['edges']]
        counts=np.zeros((64,16),dtype=np.float32)
        for s,r,t in edges:counts[t,r]+=1.;counts[s,8+r]+=1.
        base=np.concatenate((np.ones((64,1),np.float32),np.log1p(counts)),axis=1)
        feat=np.concatenate((base,np.zeros((64,2),np.float32)),axis=1)
        feat[src,-2]=1.;feat[dst,-1]=1.;nx.append(feat)
        es.extend(offset+s for s,_,_ in edges);er.extend(r for _,r,_ in edges);et.extend(offset+t for _,_,t in edges)
        qs.append(offset+src);qt.append(offset+dst);qh.append(head-4);offset+=64
    naive=(torch.as_tensor(np.concatenate(nx),dtype=torch.float32),
           torch.as_tensor(es,dtype=torch.long),torch.as_tensor(er,dtype=torch.long),
           torch.as_tensor(et,dtype=torch.long),torch.as_tensor(qs,dtype=torch.long),
           torch.as_tensor(qt,dtype=torch.long),torch.as_tensor(qh,dtype=torch.long))
    optimized=collate(graphs,queries)
    if any(not torch.equal(a,b) for a,b in zip(naive,optimized)):
        raise AssertionError('optimized collator differs from independent reference tensors')
    model = QueryRelationalTeacher()
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    targets = torch.as_tensor(([0., 1.] * 10) * 8, dtype=torch.float32)
    rounds = 3
    t0 = time.process_time()
    for _ in range(rounds):
        batch=collate(graphs,queries)
        opt.zero_grad(set_to_none=True)
        logits = model(*batch)
        loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, targets)
        loss.backward(); opt.step()
        if model.head_embedding.weight.grad is None or not torch.isfinite(model.head_embedding.weight.grad).all():
            raise AssertionError('query-head embedding is not connected to the training loss')
    train_step = (time.process_time() - t0) / rounds
    t0 = time.process_time()
    with torch.inference_mode():
        for _ in range(rounds):
            batch=collate(graphs,queries)
            model(*batch)
    eval_step = (time.process_time() - t0) / rounds
    updates = 9 * 60 * (800 // 8)
    projected = updates * (train_step + eval_step)
    return {"parameters": sum(p.numel() for p in model.parameters()),
            "profile_graphs": 8, "queries_per_graph": 20, "queries_per_batch": len(queries),
            "nodes_per_query": 64, "train_step_cpu_seconds": train_step,
            "development_step_cpu_seconds": eval_step, "projected_steps_each": updates,
            "projected_total_cpu_seconds": projected, "collator_equivalence_checked": True,
            "cap_seconds": 14400,
            "within_cap": projected <= 14400}

def file_sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--report", required=True); args = ap.parse_args()
    start = time.process_time(); schema = schema_smoke(); profile = cpu_profile()
    try:
        quota = Path("/sys/fs/cgroup/cpu.max").read_text().strip()
    except OSError:
        quota = None
    report = {"status": "PASS_DATA_FREE_SCHEMA_AND_BUDGET" if profile["within_cap"] else "NOT_RUN_INFEASIBLE_BUDGET",
              "schema": schema, "profile": profile,
              "source": {"git_commit": subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                         "working_tree_dirty": bool(subprocess.check_output(['git','status','--porcelain'],text=True).strip()),
                         "sha256": {p:file_sha(p) for p in (
                             'experiments/r101_teacher_pilot002/mechanics.py',
                             'experiments/r101_teacher_pilot002/model.py',
                             'scripts/audit_r101_teacher_pilot002_mechanics.py',
                             'scripts/smoke_r101_teacher_pilot002.py')}},
              "environment": {"python": sys.version, "platform": platform.platform(),
                              "cpu_count_visible": os.cpu_count(), "cpu_quota": quota,
                              "torch": torch.__version__, "numpy": np.__version__,
                              "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                              "profile_cpu_seconds": time.process_time() - start},
              "task_rows_generated": 0, "labels_generated": False, "model_fits": 0}
    path = Path(args.report); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "probe_pairs": 192,
                      "projected_cpu_seconds": profile["projected_total_cpu_seconds"],
                      "report": str(path)}, sort_keys=True))


if __name__ == "__main__":
    main()
