#!/usr/bin/env python3
"""Independent parser/model/output/statistics audit for R26 Task 18 H3."""
from __future__ import annotations
import argparse, hashlib, json, math, random, tarfile
from collections import deque
from pathlib import Path
import torch
from torch import nn

ARCHIVE_SHA = "0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
MEMBER = "tasks_1-20_v1-2/en-10k/qa18_size-reasoning_test.txt"
CHECKPOINT_SHA = "0d40525a12156a6cc0f281784bd1b0bd457ee6ef231c180406571ee680b193ff"
METHODS = ("marker", "bfs", "rgcn")
WIDTH, NODES, BATCH = 128, 6, 1


def digest(data):
    return hashlib.sha256(data).hexdigest()


def digest_path(path):
    return digest(Path(path).read_bytes())


def independent_parse(raw):
    rows, edges, refs = [], [], {}
    story = -1
    for physical, record in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not record.strip():
            continue
        lineno, payload = record.split(" ", 1)
        lineno = int(lineno)
        if lineno == 1:
            story += 1; edges = []; refs = {}
        columns = payload.split("\t")
        utterance = columns[0]
        if "?" not in utterance:
            if utterance.endswith(".") and " fits inside the " in utterance:
                first, second = utterance[4:-1].split(" fits inside the ", 1)
                edge = (first, second)
            elif utterance.endswith(".") and " is bigger than the " in utterance:
                first, second = utterance[4:-1].split(" is bigger than the ", 1)
                edge = (second, first)
            else:
                raise ValueError(f"unrecognized fact at data row {physical}")
            edges.append(edge); refs[lineno] = edge
            continue
        if utterance.endswith("?") and utterance.startswith("Does the "):
            first, second = utterance[len("Does the "):-1].split(" fit in the ", 1)
            source, target = first, second
        elif utterance.endswith("?") and utterance.startswith("Is the "):
            first, second = utterance[len("Is the "):-1].split(" bigger than the ", 1)
            source, target = second, first
        else:
            raise ValueError(f"unrecognized question at data row {physical}")
        if len(columns) != 3 or columns[1] not in ("yes", "no"):
            raise ValueError(f"missing QA annotation at data row {physical}")
        rows.append({"index": len(rows), "story_id": story, "query_line": lineno,
                     "facts": list(edges), "fact_by_line": dict(refs),
                     "source": source, "target": target, "gold": columns[1],
                     "support_lines": [int(x) for x in columns[2].split()]})
    return rows


def support_check(row):
    evidence = [row["fact_by_line"].get(line) for line in row["support_lines"]]
    if len(evidence) != 2 or any(x is None for x in evidence):
        return False
    source, target = ((row["source"], row["target"]) if row["gold"] == "yes"
                      else (row["target"], row["source"]))
    x, y = evidence
    return ((x[0] == source and x[1] == y[0] and y[1] == target) or
            (y[0] == source and y[1] == x[0] and x[1] == target))


def oracle(row):
    adjacency = {}
    for small, large in row["facts"]:
        adjacency.setdefault(small, set()).add(large)
    frontier, visited = [row["source"]], {row["source"]}
    while frontier:
        current = frontier.pop()
        for nxt in adjacency.get(current, ()):
            if nxt == row["target"]:
                return "yes"
            if nxt not in visited:
                visited.add(nxt); frontier.append(nxt)
    return "yes" if row["source"] == row["target"] else "no"


def local_graph(edges):
    result = {}
    for small, large in edges:
        result.setdefault(small, set()).add(large); result.setdefault(large, set())
    return {k: tuple(sorted(v)) for k, v in result.items()}


def local_bfs(graph, source, target):
    q, seen, count = deque([source]), {source}, 0
    while q:
        node = q.popleft(); count += 1
        if node == target:
            return "yes", count
        for next_node in graph.get(node, ()):
            if next_node not in seen:
                seen.add(next_node); q.append(next_node)
    return ("yes" if source == target else "no"), count


def local_marker(graph, source, target, cap=10_000):
    q, count = deque([(source, (source,))]), 0
    while q and count < cap:
        node, path = q.popleft(); count += 1
        if node == target:
            return "yes", count, False
        for nxt in graph.get(node, ()):
            if nxt not in path:
                q.append((nxt, path + (nxt,)))
    if q:
        return "no", count, True
    return ("yes" if source == target else "no"), count, False


class IndependentRGCN(nn.Module):
    def __init__(self):
        super().__init__()
        self.root1 = nn.Linear(2, WIDTH); self.rel1 = nn.Linear(2, WIDTH, bias=False)
        self.root2 = nn.Linear(WIDTH, WIDTH); self.rel2 = nn.Linear(WIDTH, WIDTH, bias=False)
        self.classifier = nn.Linear(WIDTH, 2)
    def forward(self, features, adjacency, target):
        hidden = torch.relu(self.root1(features) + self.rel1(torch.bmm(adjacency, features)))
        hidden = torch.relu(self.root2(hidden) + self.rel2(torch.bmm(adjacency, hidden)))
        return self.classifier(hidden[torch.arange(len(hidden)), target])


def independent_tensor(row):
    nouns = sorted({node for edge in row["facts"] for node in edge} | {row["source"], row["target"]})
    node_count = max(NODES, len(nouns))
    ids = {noun: i for i, noun in enumerate(nouns)}
    feature = torch.zeros((1, node_count, 2)); feature[0, ids[row["source"]], 0] = 1; feature[0, ids[row["target"]], 1] = 1
    adjacency = torch.zeros((1, node_count, node_count))
    for less, greater in row["facts"]:
        adjacency[0, ids[greater], ids[less]] = 1
    return feature, adjacency, ids[row["target"]]


def bootstrap(rows, diffs, seed, kind, reps=10_000):
    grouped = {}
    for i, row in enumerate(rows):
        grouped.setdefault(row["story_id"], []).append(i)
    groups = sorted(grouped); rng = random.Random(seed); values = []
    for _ in range(reps):
        sampled = [rng.choice(groups) for _ in groups]
        picked = [i for story in sampled for i in grouped[story]]
        if kind == "quality":
            values.append(sum(diffs[i] for i in picked) / len(picked))
        else:
            values.append(sum(diffs["rgcn"][i] for i in picked) /
                           sum(diffs["marker"][i] for i in picked))
    values.sort()
    return [values[249], values[9749]]


def expected_analysis(examples, rows, env):
    count = len(examples)
    accuracy = {method: sum(x["correct"] for x in rows[method]) / count for method in METHODS}
    diffs = [int(rows["marker"][i]["correct"]) - int(rows["rgcn"][i]["correct"]) for i in range(count)]
    quality_ci = bootstrap(examples, diffs, 20261209, "quality")
    mean_times = {m: [sum(x["seconds_per_pass"]) / len(x["seconds_per_pass"]) for x in rows[m]] for m in METHODS}
    speed = sum(mean_times["rgcn"]) / sum(mean_times["marker"])
    speed_ci = bootstrap(examples, {"rgcn": mean_times["rgcn"], "marker": mean_times["marker"]}, 20261210, "speed")
    oracle_accuracy = env["marker"]["oracle_accuracy"]
    semantic_ok = (oracle_accuracy == 1.0 and all(rows[m][i]["prediction"] == rows["marker"][i]["oracle_prediction"]
                 for m in ("marker", "bfs") for i in range(count)) and
                 all(env[m]["support_witness_valid_count"] == count for m in METHODS) and
                 env["marker"]["marker_cap_hits_first_pass"] == 0)
    quality_ok = accuracy["marker"] >= .95 and accuracy["rgcn"] >= .95 and quality_ci[0] > -.01
    storage_ok = env["marker"]["serialized_learned_model_bytes"] <= env["rgcn"]["serialized_learned_model_bytes"]
    rss_ok = env["marker"]["peak_rss_kib"] <= env["rgcn"]["peak_rss_kib"]
    speed_ok = speed_ci[0] >= 2.0
    if not semantic_ok:
        status = "NOT_RUN_SEMANTIC_MISMATCH"
    elif quality_ok and speed_ok and storage_ok and rss_ok:
        status = "H3_PASS_NARROW_SYNTHETIC_TASK"
    elif accuracy["marker"] < .95 or accuracy["rgcn"] < .95 or quality_ci[1] < -.01 or speed_ci[1] < 2.0 or not storage_ok or not rss_ok:
        status = "H3_FAIL_NARROW_SCREEN"
    else:
        status = "H3_UNCERTAIN"
    method_ms = {m: 1000 * sum(mean_times[m]) / count for m in METHODS}
    pass_ms = {m: [1000 * sum(row["seconds_per_pass"][rep] for row in rows[m]) / count
                   for rep in range(7)] for m in METHODS}
    return {"status": status, "primary_method": "marker", "accuracy": accuracy,
            "oracle_accuracy": oracle_accuracy, "classical_semantic_integrity": semantic_ok,
            "marker_minus_rgcn_accuracy_story_bootstrap_95ci": quality_ci,
            "rgcn_over_marker_complete_path_speedup": speed, "speedup_story_bootstrap_95ci": speed_ci,
            "marker_peak_rss_kib": env["marker"]["peak_rss_kib"],
            "rgcn_peak_rss_kib": env["rgcn"]["peak_rss_kib"],
            "marker_model_bytes": env["marker"]["serialized_learned_model_bytes"],
            "rgcn_checkpoint_bytes": env["rgcn"]["serialized_learned_model_bytes"],
            "quality_gate": quality_ok, "speed_gate": speed_ok, "storage_gate": storage_ok,
            "memory_gate": rss_ok, "method_mean_complete_path_ms_per_question": method_ms,
            "method_pass_mean_ms_per_question": pass_ms,
            "method_throughput_qps": {m: 1000 / method_ms[m] for m in METHODS},
            "test_questions": count, "test_stories": len({r["story_id"] for r in examples}),
            "criteria": {"absolute_accuracy_minimum": .95, "noninferiority_margin": -.01,
                         "minimum_speedup_lower_95ci": 2.0, "bootstrap_reps": 10000,
                         "quality_seed": 20261209, "speed_seed": 20261210},
            "h1_h2_energy_historical_causation": "NOT_TESTED"}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--archive", type=Path, required=True); ap.add_argument("--run", type=Path, required=True)
    args = ap.parse_args(); errors = []
    archive_raw = args.archive.read_bytes()
    if digest(archive_raw) != ARCHIVE_SHA:
        raise ValueError("archive digest mismatch")
    with tarfile.open(args.archive, "r:gz") as tf:
        test_raw = tf.extractfile(MEMBER).read()
    examples = independent_parse(test_raw); test_hash = digest(test_raw)
    manifest = json.loads((args.run / "run_manifest.json").read_text())
    if manifest.get("test_member_path") != MEMBER or manifest.get("test_member_previously_unopened") is not True:
        errors.append("manifest test-access guard mismatch")
    if not isinstance(manifest.get("registered_commit"), str) or len(manifest["registered_commit"]) != 40:
        errors.append("manifest does not record a full frozen commit hash")
    if manifest.get("source_archive_sha256") != ARCHIVE_SHA or manifest.get("checkpoint_sha256") != CHECKPOINT_SHA:
        errors.append("manifest source/model pin mismatch")
    if manifest.get("checkpoint_path") != "results/babi_task18_rgcn_adequacy_20261205_r1/rgcn_seed11.pt":
        errors.append("manifest checkpoint path mismatch")
    if manifest.get("runner_sha256") != digest_path(Path(__file__).parents[1] / "experiments/r26_babi_task18/h3_confirm.py"):
        errors.append("frozen runner digest mismatch")
    expected_order = list(METHODS); random.Random(20261209).shuffle(expected_order)
    if manifest.get("worker_order") != expected_order:
        errors.append("worker order/seed mismatch")
    if manifest.get("worker_failures"):
        errors.append("manifest records a failed worker")
    if len(manifest.get("workers", [])) != len(METHODS):
        errors.append("manifest worker coverage mismatch")
    worker_rows, worker_env = {}, {}
    torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
    checkpoint = args.run.parent / "babi_task18_rgcn_adequacy_20261205_r1/rgcn_seed11.pt"
    if digest_path(checkpoint) != CHECKPOINT_SHA:
        errors.append("frozen seed-11 checkpoint digest mismatch")
    model = IndependentRGCN(); model.load_state_dict(torch.load(checkpoint, map_location="cpu", weights_only=True)); model.eval()
    for method in METHODS:
        folder = args.run / "workers" / method
        env = json.loads((folder / "environment.json").read_text())
        access = json.loads((folder / "access_record.json").read_text())
        saved = [json.loads(line) for line in (folder / "predictions_and_times.jsonl").read_text().splitlines()]
        if len(saved) != len(examples):
            errors.append(f"{method}: question coverage mismatch")
            continue
        if env.get("test_member") != MEMBER or env.get("test_member_sha256") != test_hash:
            errors.append(f"{method}: test source identity mismatch")
        if env.get("source_archive_sha256") != ARCHIVE_SHA:
            errors.append(f"{method}: source archive pin mismatch")
        if access.get("test_member") != MEMBER or access.get("test_member_sha256") != test_hash or access.get("test_member_bytes") != len(test_raw):
            errors.append(f"{method}: immediate test-access receipt mismatch")
        if method == "rgcn" and env.get("checkpoint_sha256") != CHECKPOINT_SHA:
            errors.append("R-GCN checkpoint pin mismatch")
        if env.get("memory_source") != "/proc/self/status VmHWM/VmRSS/VmPeak/VmData":
            errors.append(f"{method}: wrong memory instrumentation")
        if env.get("peak_rss_kib") != env.get("proc_memory", {}).get("VmHWM_kib"):
            errors.append(f"{method}: HWM field mismatch")
        if env.get("peak_rss_kib", 0) <= 0:
            errors.append(f"{method}: invalid peak RSS")
        if env.get("threads") != 1 or env.get("batch_size") != 1 or env.get("repeats") != 7:
            errors.append(f"{method}: backend/repeat registration mismatch")
        expected_model_bytes = Path(args.run.parent / "babi_task18_rgcn_adequacy_20261205_r1/rgcn_seed11.pt").stat().st_size if method == "rgcn" else 0
        if env.get("serialized_learned_model_bytes") != expected_model_bytes:
            errors.append(f"{method}: model storage accounting mismatch")
        new_rows = []
        for i, (example, row) in enumerate(zip(examples, saved)):
            if int(row.get("index", -1)) != i or row.get("story_id") != example["story_id"] or row.get("query_line") != example["query_line"] or row.get("gold") != example["gold"]:
                errors.append(f"{method}: row/source alignment mismatch at {i}")
            witness = support_check(example)
            if row.get("support_witness_valid") is not witness:
                errors.append(f"{method}: support-witness mismatch at {i}")
            oracle_pred = oracle(example)
            if row.get("oracle_prediction") != oracle_pred:
                errors.append(f"oracle replay mismatch at {i}")
            graph = local_graph(example["facts"])
            if method == "bfs":
                prediction, work = local_bfs(graph, example["source"], example["target"])
                if row.get("search_work") != {"expansions": work, "cap_hit": False}:
                    errors.append(f"BFS work mismatch at {i}")
            elif method == "marker":
                prediction, work, cap = local_marker(graph, example["source"], example["target"])
                if row.get("search_work") != {"expansions": work, "cap_hit": cap}:
                    errors.append(f"marker work/cap mismatch at {i}")
            else:
                nouns = sorted({z for edge in example["facts"] for z in edge} | {example["source"], example["target"]})
                node_count = max(NODES, len(nouns))
                ids = {noun: j for j, noun in enumerate(nouns)}
                f = torch.zeros((1, node_count, 2)); f[0, ids[example["source"]], 0] = 1; f[0, ids[example["target"]], 1] = 1
                adj = torch.zeros((1, node_count, node_count))
                for small, large in example["facts"]:
                    adj[0, ids[large], ids[small]] = 1
                with torch.no_grad():
                    pred_id = int(model(f, adj, torch.tensor([ids[example["target"]]])).argmax(-1).item())
                prediction = ("no", "yes")[pred_id]
            if row.get("prediction") != prediction or row.get("correct") is not (prediction == example["gold"]):
                errors.append(f"{method}: independent prediction mismatch at {i}")
            timing = row.get("seconds_per_pass")
            parts = row.get("components_per_pass")
            if not isinstance(timing, list) or len(timing) != 7 or not isinstance(parts, list) or len(parts) != 7:
                errors.append(f"{method}: seven-pass timing archive incomplete at {i}")
            else:
                required = {"graph_or_adjacency_seconds", "execution_seconds", "output_decode_serialize_seconds",
                            "input_parser_amortized_seconds", "model_startup_amortized_seconds"}
                for rep in range(7):
                    if (not isinstance(timing[rep], (float, int)) or not math.isfinite(timing[rep]) or timing[rep] <= 0 or
                        not isinstance(parts[rep], dict) or
                        set(parts[rep]) != required or any(not isinstance(v, (float, int)) or not math.isfinite(v) or v < 0 for v in parts[rep].values())):
                        errors.append(f"{method}: malformed component timing {i}/{rep}")
                    elif abs(sum(parts[rep].values()) - timing[rep]) > 1e-9:
                        errors.append(f"{method}: timing decomposition mismatch {i}/{rep}")
                    elif abs(parts[rep]["input_parser_amortized_seconds"] - env["input_parser_amortized_seconds_per_question"]) > 1e-12:
                        errors.append(f"{method}: parser cost attribution mismatch {i}/{rep}")
                    elif abs(parts[rep]["model_startup_amortized_seconds"] - env["model_startup_amortized_seconds_per_question"]) > 1e-12:
                        errors.append(f"{method}: startup cost attribution mismatch {i}/{rep}")
            new_rows.append(row)
        if env.get("accuracy") != sum(row["correct"] for row in saved) / len(saved):
            errors.append(f"{method}: accuracy summary mismatch")
        if env.get("support_witness_valid_count") != sum(bool(support_check(example)) for example in examples):
            errors.append(f"{method}: support-witness aggregate mismatch")
        if env.get("oracle_accuracy") != sum(oracle(example) == example["gold"] for example in examples) / len(examples):
            errors.append(f"{method}: oracle accuracy summary mismatch")
        if method == "marker":
            cap_count = sum(bool(row["search_work"]["cap_hit"]) for row in saved)
            work_sum = sum(row["search_work"]["expansions"] for row in saved)
            if env.get("marker_cap_hits_first_pass") != cap_count or env.get("search_expansions_first_pass") != work_sum:
                errors.append("marker expansion/cap summary mismatch")
        pred_hash = digest("\n".join(row["prediction"] for row in saved).encode())
        if pred_hash != env.get("prediction_sha256"):
            errors.append(f"{method}: prediction checksum mismatch")
        worker_rows[method], worker_env[method] = new_rows, env
    expected = expected_analysis(examples, worker_rows, worker_env)
    saved_analysis = json.loads((args.run / "analysis.json").read_text())
    if saved_analysis != expected:
        errors.append("analysis/decision/bootstrap differs from independent recomputation")
    for method in METHODS:
        env = worker_env[method]; rows = worker_rows[method]
        for key in ("graph_or_adjacency_seconds", "execution_seconds", "output_decode_serialize_seconds"):
            observed = sum(parts[key] for row in rows for parts in row["components_per_pass"]) / (7 * len(rows))
            if abs(observed - env["mean_route_component_seconds_per_question"][key]) > 1e-12:
                errors.append(f"{method}: component mean mismatch {key}")
    manifest_workers = {x["method"]: x for x in manifest.get("workers", [])}
    for method in METHODS:
        if method not in manifest_workers or manifest_workers[method]["test_member_sha256"] != test_hash:
            errors.append(f"{method}: worker manifest mismatch")
        elif abs(manifest_workers[method]["coordinator_wall_seconds"] - worker_env[method]["worker_wall_seconds"]) > 1e-6:
            errors.append(f"{method}: parent/worker time manifest mismatch")
    if manifest.get("all_test_member_hashes_equal") is not True:
        errors.append("isolated workers did not attest identical test bytes")
    sums = {}
    for line in (args.run / "SHA256SUMS").read_text().splitlines():
        h, name = line.split("  ", 1); sums[name] = h
    for name, expected_hash in sums.items():
        path = args.run / name
        if not path.is_file() or digest_path(path) != expected_hash:
            errors.append(f"archive checksum mismatch: {name}")
    result = {"audit": "PASS" if not errors else "FAIL", "errors": errors,
              "test_member": MEMBER, "test_member_sha256": test_hash,
              "questions": len(examples), "stories": len({row["story_id"] for row in examples}),
              "official_test_opened_by_verifier": True, "independent_analysis": expected}
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
