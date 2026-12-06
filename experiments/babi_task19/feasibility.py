#!/usr/bin/env python3
"""Validation-only parser/search feasibility audit for licensed bAbI Task 19."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import resource
import subprocess
import tarfile
import time
from collections import deque
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz"
EXPECTED_ARCHIVE_SHA256 = "0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898"
TRAIN_MEMBER = "tasks_1-20_v1-2/en-valid-10k/qa19_train.txt"
VALID_MEMBER = "tasks_1-20_v1-2/en-valid-10k/qa19_valid.txt"
FACT_RE = re.compile(r"^The (\w+) is (north|south|east|west) of the (\w+)\.$")
QUESTION_RE = re.compile(r"^How do you go from (?:the )?(\w+) to (?:the )?(\w+)\?$", re.IGNORECASE)
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}
ANSWER_DIR = {"n": "north", "s": "south", "e": "east", "w": "west",
              "north": "north", "south": "south", "east": "east", "west": "west"}
MARKER_CAP = 10_000


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def read_member(tf: tarfile.TarFile, name: str) -> bytes:
    stream = tf.extractfile(name)
    if stream is None:
        raise FileNotFoundError(name)
    return stream.read()


def parse_split(raw: bytes, split: str) -> tuple[list[dict], dict]:
    start = time.perf_counter()
    decode_start = time.perf_counter()
    lines = raw.decode("utf-8").splitlines()
    inference_parse_seconds = time.perf_counter() - decode_start
    examples: list[dict] = []
    facts: list[tuple[str, str, str]] = []
    story_id = -1
    question_indices: dict[int, int] = {}
    line_count = 0
    for line in lines:
        line_count += 1
        if not line.strip():
            continue
        input_line_start = time.perf_counter()
        try:
            line_num_text, body = line.split(" ", 1)
            line_num = int(line_num_text)
        except Exception as exc:
            raise ValueError(f"{split}: malformed line {line_count}") from exc
        if line_num == 1:
            story_id += 1
            facts = []
        text = body.split("\t", 1)[0].strip()
        if "?" not in text:
            match = FACT_RE.fullmatch(text)
            if not match:
                raise ValueError(f"{split}: unsupported fact grammar at line {line_count}: {text}")
            facts.append(tuple(x.lower() for x in match.groups()))
            inference_parse_seconds += time.perf_counter() - input_line_start
            continue
        qmatch = QUESTION_RE.fullmatch(text)
        if not qmatch:
            raise ValueError(f"{split}: unsupported question grammar at line {line_count}: {text}")
        source, target = (x.lower() for x in qmatch.groups())
        inference_parse_seconds += time.perf_counter() - input_line_start
        fields = body.split("\t", 2)
        if len(fields) < 2:
            raise ValueError(f"{split}: question lacks gold answer at line {line_count}")
        raw_answer = fields[1].strip().lower()
        answer = tuple(ANSWER_DIR.get(tok.strip()) for tok in raw_answer.split(",") if tok.strip())
        if any(tok is None for tok in answer):
            raise ValueError(f"{split}: unsupported direction answer at line {line_count}: {raw_answer}")
        question_index = question_indices.get(story_id, 0)
        question_indices[story_id] = question_index + 1
        examples.append({"story_id": story_id, "question_index": question_index,
                         "facts": list(facts), "source": source, "target": target,
                         "gold": list(answer), "source_line": line_count})
    return examples, {"bytes": len(raw), "sha256": sha256_bytes(raw), "lines": line_count,
                      "stories": story_id + 1, "questions": len(examples),
                      "input_parse_seconds": inference_parse_seconds,
                      "parse_seconds_including_gold": time.perf_counter() - start}


def build_graph(facts: list[tuple[str, str, str]]) -> dict[str, list[tuple[str, str]]]:
    graph: dict[str, list[tuple[str, str]]] = {}
    for subject, direction, obj in facts:
        graph.setdefault(obj, []).append((direction, subject))
        graph.setdefault(subject, []).append((OPPOSITE[direction], obj))
    for node in graph:
        graph[node].sort()
    return graph


def bfs(graph: dict[str, list[tuple[str, str]]], source: str, target: str) -> tuple[list[str] | None, int]:
    queue = deque([source])
    predecessor: dict[str, tuple[str, str] | None] = {source: None}
    expansions = 0
    while queue:
        node = queue.popleft()
        expansions += 1
        if node == target:
            path: list[str] = []
            while predecessor[node] is not None:
                prev, direction = predecessor[node]
                path.append(direction)
                node = prev
            return list(reversed(path)), expansions
        for direction, neighbor in graph.get(node, []):
            if neighbor not in predecessor:
                predecessor[neighbor] = (node, direction)
                queue.append(neighbor)
    return None, expansions


def marker_propagation(graph: dict[str, list[tuple[str, str]]], source: str, target: str) -> tuple[list[str] | None, int, bool]:
    agenda = [(source, tuple(), frozenset((source,)))]
    candidates: list[tuple[str, ...]] = []
    expansions = 0
    while agenda and expansions < MARKER_CAP:
        node, path, visited = agenda.pop(0)
        expansions += 1
        if node == target:
            candidates.append(path)
            continue
        for direction, neighbor in graph.get(node, []):
            if neighbor not in visited:
                agenda.append((neighbor, path + (direction,), visited | {neighbor}))
    if candidates:
        return list(min(candidates, key=lambda p: (len(p), p))), expansions, False
    return None, expansions, bool(agenda)


def cluster_ci(examples: list[dict], method: str, seed: int = 1919, reps: int = 5000) -> list[float]:
    by_story: dict[int, list[int]] = {}
    for ex in examples:
        by_story.setdefault(ex["story_id"], []).append(int(ex[method] == ex["gold"]))
    ids = sorted(by_story)
    rng = __import__("numpy").random.default_rng(seed)
    draws = __import__("numpy").empty(reps)
    for i in range(reps):
        chosen = rng.integers(0, len(ids), size=len(ids))
        vals = [correct for j in chosen for correct in by_story[ids[int(j)]]]
        draws[i] = sum(vals) / len(vals)
    np = __import__("numpy")
    return [float(np.quantile(draws, .025)), float(np.quantile(draws, .975))]


def run(out: Path, registered_commit: str) -> dict:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    if head != registered_commit or dirty:
        raise RuntimeError(f"frozen clean commit required: expected {registered_commit}, got {head}; dirty={bool(dirty)}")
    archive_hash = sha256_bytes(ARCHIVE.read_bytes())
    if archive_hash != EXPECTED_ARCHIVE_SHA256:
        raise ValueError(f"archive SHA-256 mismatch: {archive_hash}")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    out.mkdir(parents=True, exist_ok=True)
    with tarfile.open(ARCHIVE, "r:gz") as tf:
        train_raw = read_member(tf, TRAIN_MEMBER)
        valid_raw = read_member(tf, VALID_MEMBER)
    train, train_meta = parse_split(train_raw, "train")
    valid, valid_meta = parse_split(valid_raw, "validation")
    # Train is used only for schema/coverage audit; no fitting or scoring.
    train_lengths = {}
    for ex in train:
        n = str(len(ex["facts"]))
        train_lengths[n] = train_lengths.get(n, 0) + 1
    val_start = time.perf_counter()
    method_times = {"bfs": [], "marker": []}
    failures = {"bfs": [], "marker": []}
    expansions = {"bfs": [], "marker": []}
    cap_hits = 0
    for ex in valid:
        graph_start = time.perf_counter()
        graph = build_graph(ex["facts"])
        graph_elapsed = time.perf_counter() - graph_start
        method_start = time.perf_counter()
        pred, count = bfs(graph, ex["source"], ex["target"])
        bfs_elapsed = time.perf_counter() - method_start
        ex["bfs"] = pred
        serialize_start = time.perf_counter()
        ex["bfs_serialized"] = ", ".join(pred or [])
        bfs_serialize_s = time.perf_counter() - serialize_start
        ex["bfs_serialize_s"] = bfs_serialize_s
        ex["bfs_expansions"] = count
        ex["bfs_graph_s"] = graph_elapsed
        ex["bfs_search_s"] = bfs_elapsed
        method_times["bfs"].append(graph_elapsed + bfs_elapsed + bfs_serialize_s)
        expansions["bfs"].append(count)
        if pred != ex["gold"]:
            failures["bfs"].append({"story_id": ex["story_id"], "line": ex["source_line"], "source": ex["source"], "target": ex["target"], "gold": ex["gold"], "prediction": pred})
        method_start = time.perf_counter()
        pred, count, capped = marker_propagation(graph, ex["source"], ex["target"])
        marker_elapsed = time.perf_counter() - method_start
        ex["marker"] = pred
        serialize_start = time.perf_counter()
        ex["marker_serialized"] = ", ".join(pred or [])
        marker_serialize_s = time.perf_counter() - serialize_start
        ex["marker_serialize_s"] = marker_serialize_s
        ex["marker_expansions"] = count
        ex["marker_search_s"] = marker_elapsed
        method_times["marker"].append(graph_elapsed + marker_elapsed + marker_serialize_s)
        expansions["marker"].append(count)
        cap_hits += int(capped)
        if pred != ex["gold"]:
            failures["marker"].append({"story_id": ex["story_id"], "line": ex["source_line"], "source": ex["source"], "target": ex["target"], "gold": ex["gold"], "prediction": pred})
    val_elapsed = time.perf_counter() - val_start
    rows = []
    for ex in valid:
        rows.append({"story_id": ex["story_id"], "source_line": ex["source_line"], "n_facts": len(ex["facts"]), "source": ex["source"], "target": ex["target"], "gold": ex["gold"], "bfs": ex["bfs"], "bfs_expansions": ex["bfs_expansions"], "marker": ex["marker"], "marker_expansions": ex["marker_expansions"]})
    (out / "validation_predictions.jsonl").write_text("\n".join(json.dumps(row, separators=(",", ":")) for row in rows) + "\n")
    metrics = {}
    for method in ("bfs", "marker"):
        accuracy = 1.0 - len(failures[method]) / max(1, len(valid))
        graph_s = sum(ex["bfs_graph_s"] for ex in valid) / len(valid)
        search_s = sum(ex[f"{method}_search_s"] for ex in valid) / len(valid)
        serialize_s = sum(ex[f"{method}_serialize_s"] for ex in valid) / len(valid)
        inference_s = graph_s + search_s + serialize_s
        metrics[method] = {"accuracy": accuracy, "story_cluster_bootstrap_95ci": cluster_ci(valid, method),
                           "failed_questions": len(failures[method]), "mean_graph_build_ms": 1000 * graph_s,
                           "mean_search_ms": 1000 * search_s, "mean_answer_serialization_ms": 1000 * serialize_s,
                           "mean_graph_build_plus_search_ms": 1000 * (graph_s + search_s),
                           "mean_graph_build_search_and_answer_serialization_ms": 1000 * inference_s,
                           "amortized_parser_ms_per_question": 1000 * valid_meta["input_parse_seconds"] / len(valid),
                           "mean_end_to_end_ms": 1000 * (valid_meta["input_parse_seconds"] / len(valid) + inference_s),
                           "mean_expansions": sum(expansions[method]) / len(expansions[method]), "failure_examples": failures[method][:50]}
    for ex in valid:
        ex["gold"] = ex["gold"]
    summary = {"status": "FEASIBILITY_PASS" if min(m["accuracy"] for m in metrics.values()) >= .95 else "FEASIBILITY_FAIL",
               "confirmatory_h3": False, "test_member_read_or_hashed": False, "train_used_for_fit": False,
               "registered_commit": head, "source_archive_sha256": archive_hash,
               "train": {**train_meta, "path": TRAIN_MEMBER, "fact_count_question_coverage": train_lengths},
               "validation": {**valid_meta, "path": VALID_MEMBER, "scoring_wall_s": val_elapsed, "marker_cap_hits": cap_hits},
               "metrics": metrics,
               "environment": {"python": platform.python_version(), "platform": platform.platform(), "cpu_model": cpu_model(), "threads": 1,
                               "peak_rss_kib": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)},
               "attribution": "Facebook, Inc., bAbI tasks v1.2, CC BY 3.0; Weston et al. (2015), arXiv:1502.05698"}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    env = {"registered_commit": head, "runner": "experiments/babi_task19/feasibility.py",
           "train_member_sha256": train_meta["sha256"], "validation_member_sha256": valid_meta["sha256"],
           "test_member_accessed": False}
    (out / "environment.json").write_text(json.dumps(env, indent=2) + "\n")
    files = []
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS":
            files.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out).as_posix()}")
    (out / "SHA256SUMS").write_text("\n".join(files) + "\n")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("registered_commit")
    args = parser.parse_args()
    print(json.dumps(run(args.run, args.registered_commit), indent=2))


if __name__ == "__main__":
    main()
