#!/usr/bin/env python3
"""Frozen isolated-worker Task 18 marker/BFS/R-GCN confirmation."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, subprocess, sys, tarfile, time
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
ARCHIVE = ROOT / "data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz"
ARCHIVE_SHA = "0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
TEST_MEMBER = "tasks_1-20_v1-2/en-10k/qa18_size-reasoning_test.txt"
CHECKPOINT = ROOT / "results/babi_task18_rgcn_adequacy_20261205_r1/rgcn_seed11.pt"
CHECKPOINT_SHA = "0d40525a12156a6cc0f281784bd1b0bd457ee6ef231c180406571ee680b193ff"
RESULT_ROOT = ROOT / "results/babi_task18_h3_20261205_r1"
WIDTH, NODES, REPEATS, MARKER_CAP = 128, 6, 7, 10_000
METHODS = ("marker", "bfs", "rgcn")


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    return sha_bytes(Path(path).read_bytes())


def require_clean_commit(registered_commit, allowed_output=None):
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    status = subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT, text=True).splitlines()
    allowed = None if allowed_output is None else Path(os.path.relpath(Path(allowed_output), ROOT)).as_posix().rstrip("/")
    dirty_paths = []
    for line in status:
        path = line[3:].strip().strip('"')
        if allowed is not None and (path == allowed or path.startswith(allowed + "/")):
            continue
        dirty_paths.append(line)
    if head != registered_commit or dirty_paths:
        raise RuntimeError(f"clean frozen commit required: expected={registered_commit}, current={head}, dirty={bool(dirty_paths)}")
    return head


def cpu_name():
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def cpu_field(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return "UNAVAILABLE"


def proc_memory():
    fields = {}
    for line in Path("/proc/self/status").read_text().splitlines():
        key, _, rest = line.partition(":")
        if key in {"VmHWM", "VmRSS", "VmPeak", "VmData"}:
            fields[key + "_kib"] = int(rest.strip().split()[0])
    if "VmHWM_kib" not in fields or "VmRSS_kib" not in fields:
        raise RuntimeError("/proc/self/status did not provide VmHWM and VmRSS")
    return fields


def parse_test(raw):
    examples, facts, fact_by_line = [], [], {}
    story_id, input_parse_s = -1, 0.0
    for physical_line, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        start = time.perf_counter()
        number_text, body = line.split(" ", 1)
        line_number = int(number_text)
        if line_number == 1:
            story_id += 1
            facts, fact_by_line = [], {}
        sentence = body.split("\t", 1)[0]
        if "?" not in sentence:
            if " fits inside the " in sentence:
                a, b = sentence[4:-1].split(" fits inside the ", 1)
                edge = (a, b)  # smaller -> larger
            elif " is bigger than the " in sentence:
                a, b = sentence[4:-1].split(" is bigger than the ", 1)
                edge = (b, a)
            else:
                raise ValueError(f"unsupported Task 18 fact at line {physical_line}")
            facts.append(edge)
            fact_by_line[line_number] = edge
            input_parse_s += time.perf_counter() - start
            continue
        if sentence.startswith("Does the "):
            a, b = sentence[len("Does the "):-1].split(" fit in the ", 1)
            source, target = a, b
        elif sentence.startswith("Is the "):
            a, b = sentence[len("Is the "):-1].split(" bigger than the ", 1)
            source, target = b, a
        else:
            raise ValueError(f"unsupported Task 18 query at line {physical_line}")
        query_facts = list(facts)
        input_parse_s += time.perf_counter() - start
        fields = body.split("\t")
        if len(fields) != 3:
            raise ValueError(f"query lacks expected answer/support fields at line {physical_line}")
        gold = fields[1]
        if gold not in ("yes", "no"):
            raise ValueError(f"unsupported answer {gold!r} at line {physical_line}")
        supports = [int(x) for x in fields[2].split()]
        examples.append({"index": len(examples), "story_id": story_id,
                         "query_line": line_number, "facts": query_facts,
                         "fact_by_line": dict(fact_by_line), "source": source,
                         "target": target, "gold": gold, "support_lines": supports})
    return examples, input_parse_s


def support_valid(ex):
    edges = [ex["fact_by_line"].get(n) for n in ex["support_lines"]]
    if len(edges) != 2 or any(edge is None for edge in edges):
        return False
    start, end = (ex["source"], ex["target"]) if ex["gold"] == "yes" else (ex["target"], ex["source"])
    a, b = edges
    return ((a[0] == start and a[1] == b[0] and b[1] == end) or
            (b[0] == start and b[1] == a[0] and a[1] == end))


def build_graph(facts):
    graph = {}
    for small, large in facts:
        graph.setdefault(small, set()).add(large)
        graph.setdefault(large, set())
    return {node: tuple(sorted(neighbors)) for node, neighbors in graph.items()}


def oracle(facts, source, target):
    graph = build_graph(facts)
    seen, pending = {source}, [source]
    while pending:
        node = pending.pop()
        for neighbor in graph.get(node, ()):
            if neighbor == target:
                return True
            if neighbor not in seen:
                seen.add(neighbor); pending.append(neighbor)
    return source == target


def bfs(graph, source, target):
    queue, seen, expansions = deque([source]), {source}, 0
    while queue:
        node = queue.popleft(); expansions += 1
        if node == target:
            return True, expansions
        for neighbor in graph.get(node, ()):
            if neighbor not in seen:
                seen.add(neighbor); queue.append(neighbor)
    return source == target, expansions


def marker(graph, source, target):
    queue, expansions = deque([(source, (source,))]), 0
    while queue and expansions < MARKER_CAP:
        node, path = queue.popleft(); expansions += 1
        if node == target:
            return True, expansions, False
        for neighbor in graph.get(node, ()):
            if neighbor not in path:
                queue.append((neighbor, path + (neighbor,)))
    if queue:
        return False, expansions, True
    return source == target, expansions, False


def rgcn_adjacency(ex, torch):
    names = sorted({v for edge in ex["facts"] for v in edge} | {ex["source"], ex["target"]})
    node_count = max(NODES, len(names))
    ids = {name: i for i, name in enumerate(names)}
    x = torch.zeros((1, node_count, 2), dtype=torch.float32)
    x[0, ids[ex["source"]], 0] = 1.0
    x[0, ids[ex["target"]], 1] = 1.0
    a = torch.zeros((1, node_count, node_count), dtype=torch.float32)
    for small, large in ex["facts"]:
        a[0, ids[large], ids[small]] = 1.0
    return x, a, ids[ex["target"]]


def model_worker_setup():
    import_start = time.perf_counter()
    import torch
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    from experiments.r26_babi_task18.rgcn_adequacy import RGCN
    torch_import_s = time.perf_counter() - import_start
    labels = ["no", "yes"]
    load_start = time.perf_counter()
    model = RGCN().cpu()
    model.load_state_dict(torch.load(CHECKPOINT, map_location="cpu", weights_only=True))
    model.eval()
    model_load_s = time.perf_counter() - load_start
    return torch, model, labels, torch_import_s, model_load_s


def execute(method, ex, graph, learned):
    if method == "bfs":
        t0 = time.perf_counter(); answer, work = bfs(graph, ex["source"], ex["target"]); exec_s = time.perf_counter() - t0
        work = {"expansions": work, "cap_hit": False}
        graph_s = 0.0
    elif method == "marker":
        t0 = time.perf_counter(); answer, work_count, cap_hit = marker(graph, ex["source"], ex["target"]); exec_s = time.perf_counter() - t0
        work = {"expansions": work_count, "cap_hit": cap_hit}
        graph_s = 0.0
    else:
        torch, model, labels = learned
        t0 = time.perf_counter(); x, a, target = rgcn_adjacency(ex, torch); graph_s = time.perf_counter() - t0
        t0 = time.perf_counter()
        with torch.no_grad():
            cls = int(model(x, a, torch.tensor([target], dtype=torch.long)).argmax(-1).item())
        exec_s = time.perf_counter() - t0
        t0 = time.perf_counter(); label = labels[cls]; serialized = json.dumps(label, separators=(",", ":")).encode("utf-8"); decode_s = time.perf_counter() - t0
        return label, serialized, {"expansions": None, "cap_hit": False}, {
            "graph_or_adjacency_seconds": graph_s,
            "execution_seconds": exec_s,
            "output_decode_serialize_seconds": decode_s}
    t0 = time.perf_counter(); label = "yes" if answer else "no"; serialized = json.dumps(label, separators=(",", ":")).encode("utf-8"); decode_s = time.perf_counter() - t0
    return label, serialized, work, {"graph_or_adjacency_seconds": graph_s,
                                    "execution_seconds": exec_s,
                                    "output_decode_serialize_seconds": decode_s}


def worker(method, out, registered_commit, allowed_output_root):
    out = Path(out)
    allowed_root = Path(allowed_output_root).resolve()
    if allowed_root != RESULT_ROOT.resolve() or out.resolve().parent != allowed_root / "workers":
        raise RuntimeError("worker output must stay inside the preregistered R26 result directory")
    head = require_clean_commit(registered_commit, allowed_root)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    out.mkdir(parents=True, exist_ok=True)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[key] = "1"
    if sha_file(ARCHIVE) != ARCHIVE_SHA or sha_file(CHECKPOINT) != CHECKPOINT_SHA:
        raise ValueError("pinned source/checkpoint digest mismatch")
    read_start = time.perf_counter()
    with tarfile.open(ARCHIVE, "r:gz") as tf:
        raw = tf.extractfile(TEST_MEMBER).read()
    archive_read_s = time.perf_counter() - read_start
    (out / "access_record.json").write_text(json.dumps({"registered_commit": head, "test_member": TEST_MEMBER,
        "test_member_sha256": sha_bytes(raw), "test_member_bytes": len(raw),
        "source_archive_sha256": ARCHIVE_SHA, "accessed_by_frozen_worker": True}, indent=2)+"\n")
    examples, parser_s = parse_test(raw)
    if not examples:
        raise ValueError("empty test member")
    supports = [support_valid(e) for e in examples]
    oracle_answers = ["yes" if oracle(e["facts"], e["source"], e["target"]) else "no" for e in examples]
    learned = None; torch_import_s = model_load_s = 0.0
    if method == "rgcn":
        torch, model, labels, torch_import_s, model_load_s = model_worker_setup()
        learned = (torch, model, labels)
    first_graph = build_graph(examples[0]["facts"]) if method in ("marker", "bfs") else None
    execute(method, examples[0], first_graph, learned)  # fixed unmeasured warm-up
    n = len(examples)
    startup_amortized = (torch_import_s + model_load_s) / n
    parser_amortized = parser_s / n
    base_rows, times_by_query, components_by_query = [], [[] for _ in examples], [[] for _ in examples]
    for rep in range(REPEATS):
        predictions = []
        for i, ex in enumerate(examples):
            if method in ("marker", "bfs"):
                t0 = time.perf_counter(); graph = build_graph(ex["facts"]); graph_s = time.perf_counter() - t0
                label, serialized, work, parts = execute(method, ex, graph, learned)
                parts["graph_or_adjacency_seconds"] = graph_s
            else:
                label, serialized, work, parts = execute(method, ex, None, learned)
            if label not in ("yes", "no"):
                raise ValueError("method emitted an invalid label")
            complete = sum(parts.values()) + parser_amortized + startup_amortized
            if complete <= 0:
                raise RuntimeError("nonpositive complete-path time")
            predictions.append(label)
            if rep == 0:
                base_rows.append({"index": i, "story_id": ex["story_id"], "query_line": ex["query_line"],
                                  "gold": ex["gold"], "prediction": label, "correct": label == ex["gold"],
                                  "oracle_prediction": oracle_answers[i], "support_witness_valid": supports[i],
                                  "search_work": work})
            elif label != base_rows[i]["prediction"]:
                raise RuntimeError(f"{method} produced nondeterministic prediction at row {i}, repeat {rep}")
            times_by_query[i].append(complete)
            components_by_query[i].append({**parts, "input_parser_amortized_seconds": parser_amortized,
                                            "model_startup_amortized_seconds": startup_amortized})
    serialized_model_bytes = CHECKPOINT.stat().st_size if method == "rgcn" else 0
    mean_components = {key: sum(c[key] for row in components_by_query for c in row) / (REPEATS * n)
                       for key in ("graph_or_adjacency_seconds", "execution_seconds", "output_decode_serialize_seconds")}
    final_rows = []
    for i, row in enumerate(base_rows):
        row["seconds_per_pass"] = times_by_query[i]
        row["components_per_pass"] = components_by_query[i]
        final_rows.append(row)
    mem = proc_memory()
    summary = {"method": method, "test_member": TEST_MEMBER,
               "test_member_sha256": sha_bytes(raw), "source_archive_sha256": sha_file(ARCHIVE),
               "checkpoint_sha256": CHECKPOINT_SHA if method == "rgcn" else None,
               "test_questions": n, "test_stories": len({e["story_id"] for e in examples}),
               "input_parser_seconds_excluding_gold": parser_s,
               "input_parser_amortized_seconds_per_question": parser_amortized,
               "archive_read_and_decompression_seconds_excluded_from_serving": archive_read_s,
               "torch_import_seconds": torch_import_s, "model_construct_load_seconds": model_load_s,
               "model_startup_amortized_seconds_per_question": startup_amortized,
               "mean_route_component_seconds_per_question": mean_components,
               "worker_wall_seconds": None, "repeats": REPEATS, "warmups": 1, "batch_size": 1,
               "serialized_learned_model_bytes": serialized_model_bytes,
               "runtime_source_bytes": Path(__file__).stat().st_size,
               "accuracy": sum(row["correct"] for row in final_rows) / n,
               "oracle_accuracy": sum(row["oracle_prediction"] == row["gold"] for row in final_rows) / n,
               "support_witness_valid_count": sum(supports),
               "search_expansions_first_pass": sum(row["search_work"]["expansions"] or 0 for row in final_rows),
               "marker_cap_hits_first_pass": sum(bool(row["search_work"]["cap_hit"]) for row in final_rows),
               "peak_rss_kib": mem["VmHWM_kib"], "proc_memory": mem,
               "memory_source": "/proc/self/status VmHWM/VmRSS/VmPeak/VmData",
               "cpu_model": cpu_name(),
               "cpu_governor": cpu_field("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"),
               "cpu_frequency_khz_at_worker_summary": cpu_field("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq"),
               "platform": platform.platform(), "python": platform.python_version(),
               "backend": "PyTorch CPU, float32" if method == "rgcn" else "Python CPU scalar",
               "torch": None if method != "rgcn" else learned[0].__version__,
               "threads": 1, "energy": "NOT_MEASURED",
               "prediction_sha256": sha_bytes("\n".join(row["prediction"] for row in final_rows).encode())}
    (out / "predictions_and_times.jsonl").write_text("".join(json.dumps(row, separators=(",", ":"))+"\n" for row in final_rows))
    (out / "environment.json").write_text(json.dumps(summary, indent=2)+"\n")
    print(json.dumps({"method": method, "questions": n, "accuracy": summary["accuracy"],
                      "peak_rss_kib": summary["peak_rss_kib"], "parser_seconds": parser_s}, indent=2))


def cluster_bootstrap(rows_by_method, metric, seed, reps=10_000):
    baseline = rows_by_method["marker"]
    groups = {}
    for i, row in enumerate(baseline):
        groups.setdefault(int(row["story_id"]), []).append(i)
    story_ids = sorted(groups); rng = random.Random(seed); draws = []
    for _ in range(reps):
        chosen = [rng.choice(story_ids) for _ in story_ids]
        indices = [i for sid in chosen for i in groups[sid]]
        if metric == "accuracy_difference":
            a = rows_by_method["marker"]; b = rows_by_method["rgcn"]
            draws.append(sum(int(a[i]["correct"]) - int(b[i]["correct"]) for i in indices) / len(indices))
        else:
            a = rows_by_method["marker"]; b = rows_by_method["rgcn"]
            draws.append(sum(sum(b[i]["seconds_per_pass"]) / len(b[i]["seconds_per_pass"]) for i in indices) /
                          sum(sum(a[i]["seconds_per_pass"]) / len(a[i]["seconds_per_pass"]) for i in indices))
    draws.sort()
    return [draws[249], draws[9749]]


def analyze(out):
    rows, env = {}, {}
    for method in METHODS:
        base = out / "workers" / method
        rows[method] = [json.loads(line) for line in (base / "predictions_and_times.jsonl").read_text().splitlines()]
        env[method] = json.loads((base / "environment.json").read_text())
    n = len(rows["marker"])
    if any(len(rows[m]) != n for m in METHODS):
        raise ValueError("worker question count mismatch")
    if any([(r["story_id"], r["query_line"], r["gold"]) for r in rows[m]] !=
           [(r["story_id"], r["query_line"], r["gold"]) for r in rows["marker"]] for m in METHODS):
        raise ValueError("workers are not aligned on identical questions")
    accuracy = {m: sum(r["correct"] for r in rows[m]) / n for m in METHODS}
    oracle_accuracy = env["marker"]["oracle_accuracy"]
    semantic_integrity = (oracle_accuracy == 1.0 and
                          all(rows[m][i]["prediction"] == rows["marker"][i]["oracle_prediction"]
                              for m in ("marker", "bfs") for i in range(n)) and
                          all(env[m]["support_witness_valid_count"] == n for m in METHODS) and
                          env["marker"]["marker_cap_hits_first_pass"] == 0)
    accuracy_ci = cluster_bootstrap(rows, "accuracy_difference", 20261209)
    speed_ci = cluster_bootstrap(rows, "speed_ratio", 20261210)
    mean_time = {m: [sum(r["seconds_per_pass"]) / len(r["seconds_per_pass"]) for r in rows[m]] for m in METHODS}
    speed = sum(mean_time["rgcn"]) / sum(mean_time["marker"])
    method_ms = {m: 1000 * sum(mean_time[m]) / n for m in METHODS}
    pass_ms = {m: [1000 * sum(row["seconds_per_pass"][rep] for row in rows[m]) / n
                   for rep in range(REPEATS)] for m in METHODS}
    throughput = {m: 1000 / method_ms[m] for m in METHODS}
    quality = accuracy["marker"] >= .95 and accuracy["rgcn"] >= .95 and accuracy_ci[0] > -.01
    storage = env["marker"]["serialized_learned_model_bytes"] <= env["rgcn"]["serialized_learned_model_bytes"]
    memory = env["marker"]["peak_rss_kib"] <= env["rgcn"]["peak_rss_kib"]
    speed_gate = speed_ci[0] >= 2.0
    if not semantic_integrity:
        status = "NOT_RUN_SEMANTIC_MISMATCH"
    elif quality and speed_gate and storage and memory:
        status = "H3_PASS_NARROW_SYNTHETIC_TASK"
    elif accuracy["marker"] < .95 or accuracy["rgcn"] < .95 or accuracy_ci[1] < -.01 or speed_ci[1] < 2.0 or not storage or not memory:
        status = "H3_FAIL_NARROW_SCREEN"
    else:
        status = "H3_UNCERTAIN"
    return {"status": status, "primary_method": "marker", "accuracy": accuracy,
            "oracle_accuracy": oracle_accuracy, "classical_semantic_integrity": semantic_integrity,
            "marker_minus_rgcn_accuracy_story_bootstrap_95ci": accuracy_ci,
            "rgcn_over_marker_complete_path_speedup": speed,
            "speedup_story_bootstrap_95ci": speed_ci,
            "marker_peak_rss_kib": env["marker"]["peak_rss_kib"],
            "rgcn_peak_rss_kib": env["rgcn"]["peak_rss_kib"],
            "marker_model_bytes": env["marker"]["serialized_learned_model_bytes"],
            "rgcn_checkpoint_bytes": env["rgcn"]["serialized_learned_model_bytes"],
            "quality_gate": quality, "speed_gate": speed_gate, "storage_gate": storage,
            "memory_gate": memory, "method_mean_complete_path_ms_per_question": method_ms,
            "method_pass_mean_ms_per_question": pass_ms,
            "method_throughput_qps": throughput,
            "test_questions": n, "test_stories": len({r["story_id"] for r in rows["marker"]}),
            "criteria": {"absolute_accuracy_minimum": .95, "noninferiority_margin": -.01,
                         "minimum_speedup_lower_95ci": 2.0, "bootstrap_reps": 10000,
                         "quality_seed": 20261209, "speed_seed": 20261210},
            "h1_h2_energy_historical_causation": "NOT_TESTED"}


def coordinator(out, registered_commit):
    out = Path(out)
    if out.resolve() != RESULT_ROOT.resolve():
        raise ValueError(f"frozen R26 output path required: {RESULT_ROOT}")
    head = require_clean_commit(registered_commit)
    if sha_file(ARCHIVE) != ARCHIVE_SHA or sha_file(CHECKPOINT) != CHECKPOINT_SHA:
        raise ValueError("pinned archive/checkpoint digest mismatch")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    out.mkdir(parents=True, exist_ok=True); workers = out / "workers"; workers.mkdir()
    order = list(METHODS); random.Random(20261209).shuffle(order); manifest_workers = []; failures = []
    for method in order:
        dest = workers / method
        command = [sys.executable, str(Path(__file__).resolve()), "--worker", method, "--run", str(dest),
                   "--registered-commit", head, "--allowed-output-root", str(out)]
        start = time.perf_counter()
        proc = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
        elapsed = time.perf_counter() - start
        if proc.returncode != 0:
            failure = {"method": method, "command": command, "returncode": proc.returncode,
                       "coordinator_wall_seconds": elapsed, "stdout": proc.stdout, "stderr": proc.stderr,
                       "access_record": json.loads((dest / "access_record.json").read_text()) if (dest / "access_record.json").is_file() else None}
            failures.append(failure)
            (dest / "worker_error.json").write_text(json.dumps(failure, indent=2)+"\n")
            continue
        env = json.loads((dest / "environment.json").read_text()); env["worker_wall_seconds"] = elapsed
        (dest / "environment.json").write_text(json.dumps(env, indent=2)+"\n")
        manifest_workers.append({"method": method, "command": command, "coordinator_wall_seconds": elapsed,
                                 "stdout": proc.stdout.strip(), "test_member_sha256": env["test_member_sha256"]})
    hashes_equal = (not failures and len({x["test_member_sha256"] for x in manifest_workers}) == 1)
    if not failures and not hashes_equal:
        failures.append({"status": "WORKERS_READ_DIFFERENT_TEST_BYTES",
                         "test_member_hashes": {x["method"]: x["test_member_sha256"] for x in manifest_workers}})
    analysis = analyze(out) if not failures else None
    manifest = {"registered_commit": head, "test_member_previously_unopened": True,
                "test_member_path": TEST_MEMBER, "source_archive_sha256": ARCHIVE_SHA,
                "checkpoint_sha256": CHECKPOINT_SHA, "checkpoint_path": str(CHECKPOINT.relative_to(ROOT)),
                "runner_sha256": sha_file(__file__), "worker_order_seed": 20261209,
                "worker_order": order, "workers": manifest_workers,
                "worker_failures": failures,
                "all_test_member_hashes_equal": hashes_equal}
    if analysis is not None:
        (out / "analysis.json").write_text(json.dumps(analysis, indent=2)+"\n")
    else:
        (out / "run_failure.json").write_text(json.dumps({"status": "RUN_FAILED; CHECK_ACCESS_RECORDS",
            "failures": failures,
            "successful_worker_test_hashes": {x["method"]: x["test_member_sha256"] for x in manifest_workers},
            "test_access_records": [x.get("access_record") for x in failures]}, indent=2)+"\n")
    (out / "run_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    files = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            files.append(f"{sha_file(path)}  {path.relative_to(out).as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(files)+"\n")
    print(json.dumps(analysis if analysis is not None else {"status": "RUN_FAILED_ARCHIVED", "failures": failures}, indent=2))
    if failures:
        raise SystemExit(1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--registered-commit", required=True); ap.add_argument("--worker", choices=METHODS)
    ap.add_argument("--allowed-output-root", type=Path)
    args = ap.parse_args()
    if args.worker:
        if args.allowed_output_root is None:
            ap.error("worker requires --allowed-output-root so only its archived run output is excluded from clean-tree guard")
        worker(args.worker, args.run, args.registered_commit, args.allowed_output_root)
    else:
        coordinator(args.run, args.registered_commit)


if __name__ == "__main__":
    main()
