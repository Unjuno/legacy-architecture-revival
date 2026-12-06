#!/usr/bin/env python3
"""Run the preregistered HotpotQA bridge-support document retrieval pilot."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import os
import platform
import re
import resource
import subprocess
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any

import numpy as np
import pyarrow
import pyarrow.parquet as pq

DATA_REVISION = "1908d6afbbead072334abe2965f91bd2709910ab"
DATA_FILE = "distractor/validation-00000-of-00001.parquet"
EXPECTED_DATA_SHA256 = "c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6"
BOOTSTRAP_SEED = 314159
BOOTSTRAP_REPLICATES = 10_000
TIMING_REPEATS = 5
WORD_RE = re.compile(r"\w+", flags=re.UNICODE)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def tokens(text: str) -> list[str]:
    return WORD_RE.findall(unicodedata.normalize("NFKC", text).casefold())


def contains_phrase(haystack: list[str], phrase: list[str]) -> bool:
    if not phrase or len(phrase) > len(haystack):
        return False
    width = len(phrase)
    return any(haystack[i:i + width] == phrase for i in range(len(haystack) - width + 1))


def bm25_rank(question: str, titles: list[str], sentences: list[list[str]]) -> tuple[list[int], dict[str, int]]:
    query = tokens(question)
    doc_tokens = [tokens(title + " " + " ".join(sents)) for title, sents in zip(titles, sentences)]
    n_docs = len(doc_tokens)
    lengths = [len(x) for x in doc_tokens]
    avgdl = sum(lengths) / max(n_docs, 1)
    term_freqs = [collections.Counter(x) for x in doc_tokens]
    doc_freq: collections.Counter[str] = collections.Counter()
    for tf in term_freqs:
        doc_freq.update(tf.keys())
    scores: list[float] = []
    k1, b = 1.2, 0.75
    for tf, dl in zip(term_freqs, lengths):
        score = 0.0
        for term in query:
            f = tf.get(term, 0)
            if not f:
                continue
            df = doc_freq[term]
            idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
            score += idf * (f * (k1 + 1.0)) / (f + k1 * (1.0 - b + b * dl / max(avgdl, 1e-12)))
        scores.append(score)
    order = sorted(range(n_docs), key=lambda i: (-scores[i], i))[:2]
    work = {
        "query_token_count": len(query),
        "document_token_visits": sum(lengths),
        "query_term_document_lookups": len(query) * n_docs,
        "scored_term_matches": sum(1 for tf in term_freqs for term in query if tf.get(term, 0)),
    }
    return order, work


def marker_rank(question: str, titles: list[str], sentences: list[list[str]]) -> tuple[list[int], dict[str, int], bool]:
    n_docs = len(titles)
    title_tokens = [tokens(x) for x in titles]
    question_tokens = tokens(question)
    seeds = [i for i, title in enumerate(title_tokens) if contains_phrase(question_tokens, title)]
    edges = [set() for _ in range(n_docs)]
    phrase_checks = 0
    for src in range(n_docs):
        for sentence in sentences[src]:
            sent_tokens = tokens(sentence)
            for dst in range(n_docs):
                if src == dst:
                    continue
                phrase_checks += 1
                if contains_phrase(sent_tokens, title_tokens[dst]):
                    edges[src].add(dst)
    edge_count = sum(map(len, edges))
    distances: dict[int, dict[int, int]] = {}
    expanded = 0
    transitions = 0
    for seed in seeds:
        seen = {seed: 0}
        queue = collections.deque([seed])
        while queue:
            node = queue.popleft()
            depth = seen[node]
            expanded += 1
            if depth >= 2:
                continue
            for target in sorted(edges[node]):
                transitions += 1
                if target not in seen:
                    seen[target] = depth + 1
                    queue.append(target)
        distances[seed] = seen
    rows: list[tuple[int, int, int]] = []
    for target in range(n_docs):
        ds = [by_seed[target] for by_seed in distances.values() if target in by_seed]
        rows.append(( -len(ds), sum(ds) if ds else 0, target))
    if not seeds:
        order = [0, 1]
    else:
        order = [x[2] for x in sorted(rows)[:2]]
    work = {
        "question_title_phrase_checks": n_docs,
        "sentence_title_phrase_checks": phrase_checks,
        "directed_graph_edges": edge_count,
        "marker_states_expanded": expanded,
        "marker_edge_transitions": transitions,
        "seed_count": len(seeds),
    }
    return order, work, not bool(seeds)


def eligible_examples(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    eligible: list[dict[str, Any]] = []
    counts = {
        "total_rows": len(rows),
        "bridge_rows": 0,
        "bridge_rows_two_support_titles": 0,
        "bridge_rows_ten_contexts": 0,
        "eligible_rows": 0,
        "excluded_bridge_wrong_context_count": 0,
    }
    seen: set[str] = set()
    for row in rows:
        rid = row["id"]
        if rid in seen:
            raise ValueError(f"duplicate input id: {rid}")
        seen.add(rid)
        if row["type"] != "bridge":
            continue
        counts["bridge_rows"] += 1
        context = row["context"]
        titles = context["title"]
        sentences = context["sentences"]
        support = row["supporting_facts"]
        gold_titles = sorted(set(support["title"]))
        if len(gold_titles) != 2:
            continue
        counts["bridge_rows_two_support_titles"] += 1
        if len(titles) != 10:
            counts["excluded_bridge_wrong_context_count"] += 1
            continue
        counts["bridge_rows_ten_contexts"] += 1
        if len(set(titles)) != len(titles):
            raise ValueError(f"duplicate context title in eligible input {rid}")
        if len(titles) != len(sentences):
            raise ValueError(f"context title/sentence mismatch in {rid}")
        if not set(gold_titles).issubset(set(titles)):
            raise ValueError(f"support title absent from context in {rid}")
        eligible.append({
            "id": rid,
            "question": row["question"],
            "titles": titles,
            "sentences": sentences,
            "gold_indices": [titles.index(x) for x in gold_titles],
            "level": row.get("level"),
        })
    counts["eligible_rows"] = len(eligible)
    return eligible, counts


def bootstrap_mean_ci(deltas: np.ndarray, seed: int) -> list[float]:
    rng = np.random.default_rng(seed)
    n = len(deltas)
    values = np.empty(BOOTSTRAP_REPLICATES, dtype=np.float64)
    batch = 128
    for start in range(0, BOOTSTRAP_REPLICATES, batch):
        size = min(batch, BOOTSTRAP_REPLICATES - start)
        idx = rng.integers(0, n, size=(size, n))
        values[start:start + size] = deltas[idx].mean(axis=1)
    return [float(x) for x in np.quantile(values, [0.025, 0.975])]


def bootstrap_median_ci(values: np.ndarray, seed: int) -> list[float]:
    rng = np.random.default_rng(seed)
    n = len(values)
    reps = np.empty(BOOTSTRAP_REPLICATES, dtype=np.float64)
    batch = 128
    for start in range(0, BOOTSTRAP_REPLICATES, batch):
        size = min(batch, BOOTSTRAP_REPLICATES - start)
        idx = rng.integers(0, n, size=(size, n))
        reps[start:start + size] = np.median(values[idx], axis=1)
    return [float(x) for x in np.quantile(reps, [0.025, 0.975])]


def metrics(preds: list[list[int]], gold: list[list[int]]) -> dict[str, Any]:
    exact = np.array([set(p) == set(g) for p, g in zip(preds, gold)], dtype=np.float64)
    hit_counts = np.array([len(set(p) & set(g)) for p, g in zip(preds, gold)], dtype=np.float64)
    correct = int(hit_counts.sum())
    denom = 2 * len(gold)
    p = correct / denom if denom else 0.0
    r = correct / denom if denom else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return {
        "exact_two_title_accuracy": float(exact.mean()) if len(exact) else 0.0,
        "support_title_precision_at_2": p,
        "support_title_recall_at_2": r,
        "support_title_f1_at_2": f1,
        "correct_support_titles": correct,
        "total_gold_support_titles": denom,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path, help="Pinned HotpotQA distractor validation Parquet")
    parser.add_argument("--out", required=True, type=Path, help="New output directory; must not exist")
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit(f"output directory already exists: {args.out}")
    if not args.input.is_file():
        raise SystemExit(f"input file not found: {args.input}")
    input_hash = sha256_file(args.input)
    if input_hash != EXPECTED_DATA_SHA256:
        raise SystemExit(f"unexpected input SHA-256 {input_hash}; expected {EXPECTED_DATA_SHA256}")

    table = pq.read_table(args.input, use_threads=False)
    rows = table.to_pylist()
    examples, filter_counts = eligible_examples(rows)
    if len(examples) < 500:
        raise SystemExit(f"NOT_RUN: only {len(examples)} eligible examples (<500)")
    gold = [x["gold_indices"] for x in examples]
    n = len(examples)
    bm25_preds: list[list[int]] = [[] for _ in range(n)]
    marker_preds: list[list[int]] = [[] for _ in range(n)]
    bm25_work: list[dict[str, int]] = [{} for _ in range(n)]
    marker_work: list[dict[str, int]] = [{} for _ in range(n)]
    marker_seed_miss = np.zeros(n, dtype=bool)
    bm25_times = np.zeros((TIMING_REPEATS, n), dtype=np.float64)
    marker_times = np.zeros((TIMING_REPEATS, n), dtype=np.float64)

    # Warm up both deterministic code paths before timed passes.
    for row in examples[:min(50, n)]:
        bm25_rank(row["question"], row["titles"], row["sentences"])
        marker_rank(row["question"], row["titles"], row["sentences"])

    pass_wall_seconds: dict[str, list[float]] = {"bm25": [], "marker": []}
    for repeat in range(TIMING_REPEATS):
        wall = {"bm25": 0, "marker": 0}
        for i, row in enumerate(examples):
            order = ("marker", "bm25") if (i + repeat) % 2 == 0 else ("bm25", "marker")
            for method in order:
                start = time.perf_counter_ns()
                if method == "bm25":
                    pred, work = bm25_rank(row["question"], row["titles"], row["sentences"])
                    _formatted_output = json.dumps([row["titles"][j] for j in pred], ensure_ascii=False)
                    elapsed = time.perf_counter_ns() - start
                    bm25_times[repeat, i] = elapsed / 1e6
                    wall["bm25"] += elapsed
                    if repeat == 0:
                        bm25_preds[i], bm25_work[i] = pred, work
                else:
                    pred, work, seed_miss = marker_rank(row["question"], row["titles"], row["sentences"])
                    _formatted_output = json.dumps([row["titles"][j] for j in pred], ensure_ascii=False)
                    elapsed = time.perf_counter_ns() - start
                    marker_times[repeat, i] = elapsed / 1e6
                    wall["marker"] += elapsed
                    if repeat == 0:
                        marker_preds[i], marker_work[i] = pred, work
                        marker_seed_miss[i] = seed_miss
        pass_wall_seconds["bm25"].append(wall["bm25"] / 1e9)
        pass_wall_seconds["marker"].append(wall["marker"] / 1e9)

    bm25_metric = metrics(bm25_preds, gold)
    marker_metric = metrics(marker_preds, gold)
    exact_deltas = np.array([
        float(set(m) == set(g)) - float(set(b) == set(g))
        for b, m, g in zip(bm25_preds, marker_preds, gold)
    ], dtype=np.float64)
    per_query_speedup = np.median(bm25_times, axis=0) / np.maximum(np.median(marker_times, axis=0), 1e-9)
    paired_latency_ci = bootstrap_median_ci(per_query_speedup, BOOTSTRAP_SEED)
    accuracy_ci = bootstrap_mean_ci(exact_deltas, BOOTSTRAP_SEED)
    accuracy_delta = float(exact_deltas.mean())
    median_bm25_ms = float(np.median(np.median(bm25_times, axis=0)))
    median_marker_ms = float(np.median(np.median(marker_times, axis=0)))
    if accuracy_delta >= 0.02 and accuracy_ci[0] > 0 and median_marker_ms <= median_bm25_ms:
        status = "PASS"
    elif accuracy_ci[1] < 0.02 or (median_marker_ms > median_bm25_ms and accuracy_delta < 0.02):
        status = "FAIL"
    else:
        status = "UNCERTAIN"

    args.out.mkdir(parents=True)
    pred_path = args.out / "predictions.jsonl"
    with pred_path.open("w", encoding="utf-8") as f:
        for i, row in enumerate(examples):
            record = {
                "id": row["id"],
                "level": row["level"],
                "gold_context_indices": gold[i],
                "bm25_context_indices": bm25_preds[i],
                "marker_context_indices": marker_preds[i],
                "marker_seed_miss": bool(marker_seed_miss[i]),
                "bm25_latency_ms_by_repeat": [float(x) for x in bm25_times[:, i]],
                "marker_latency_ms_by_repeat": [float(x) for x in marker_times[:, i]],
                "bm25_work": bm25_work[i],
                "marker_work": marker_work[i],
            }
            f.write(json.dumps(record, sort_keys=True) + "\n")

    manifest = {
        "study": "R1 HotpotQA supporting-document retrieval pilot",
        "status": status,
        "protocol": "research/R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md",
        "dataset": {
            "repository": "hotpotqa/hotpot_qa",
            "revision": DATA_REVISION,
            "path": DATA_FILE,
            "split": "distractor/validation",
            "license": "CC BY-SA 4.0",
            "attribution": "Yang et al. (2018), HotpotQA",
            "input_file": args.input.name,
            "input_sha256": input_hash,
        },
        "counts": filter_counts,
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "processor": platform.processor() or "not reported by platform module",
            "cpu_count_exposed": os.cpu_count(),
            "cpu_model": "AMD EPYC 9V74; 5 CPUs exposed (lscpu)",
            "clock_control": "not pinned; cloud virtual CPU",
            "batch_size": 1,
            "processes": 1,
            "parquet_read_threads": 1,
            "pyarrow": pyarrow.__version__,
            "numpy": np.__version__,
            "precision": "Python float64 for metrics; Python float for scoring",
            "backends": "Python standard library BM25 and marker propagation",
            "repository_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "runner_sha256": sha256_file(Path(__file__).resolve()),
        },
        "measurement": {
            "timing_repeats": TIMING_REPEATS,
            "warmup_examples": min(50, n),
            "schedule": "interleaved per query, alternating method order by query and repeat",
            "latency_scope": "question tokenization, per-query index/graph construction, ranking and result formatting; Parquet loading excluded",
            "per_pass_wall_seconds": pass_wall_seconds,
            "harness_peak_rss_bytes": int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024),
            "persistent_index_bytes": 0,
        },
        "bootstrap": {
            "replicates": BOOTSTRAP_REPLICATES,
            "accuracy_seed": BOOTSTRAP_SEED,
            "latency_seed": BOOTSTRAP_SEED,
            "accuracy_metric": "paired exact two-title accuracy difference, marker minus BM25",
            "latency_metric": "median per-query BM25/marker latency ratio",
            "interval": "percentile 95%",
        },
        "limits": [
            "public benchmark split; not blind confirmation",
            "document title retrieval only; no answer generation or sentence-level proof evaluation",
            "no learned extractor; H1 and H2 not tested",
            "latency is CPU/environment-specific; clocks not pinned",
            "method operation counts are different units",
        ],
    }
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    summary = {
        "study_status": status,
        "eligible_n": n,
        "primary_metric": "exact_two_title_accuracy",
        "bm25": bm25_metric,
        "marker_passing": marker_metric,
        "paired_marker_minus_bm25_accuracy_delta": accuracy_delta,
        "paired_accuracy_delta_95_ci": accuracy_ci,
        "median_per_query_latency_ms": {
            "bm25": median_bm25_ms,
            "marker_passing": median_marker_ms,
            "marker_speedup_ratio_bm25_over_marker": median_bm25_ms / max(median_marker_ms, 1e-9),
            "paired_speedup_ratio_95_ci": paired_latency_ci,
        },
        "p95_per_query_latency_ms": {
            "bm25": float(np.quantile(np.median(bm25_times, axis=0), 0.95)),
            "marker_passing": float(np.quantile(np.median(marker_times, axis=0), 0.95)),
        },
        "throughput_queries_per_second_across_timed_passes": {
            "bm25": n * TIMING_REPEATS / sum(pass_wall_seconds["bm25"]),
            "marker_passing": n * TIMING_REPEATS / sum(pass_wall_seconds["marker"]),
        },
        "marker_seed_miss_count": int(marker_seed_miss.sum()),
        "mean_method_work_counts": {
            "bm25": {key: float(np.mean([w[key] for w in bm25_work])) for key in bm25_work[0]},
            "marker_passing": {key: float(np.mean([w[key] for w in marker_work])) for key in marker_work[0]},
        },
        "work_count_note": "Method-specific diagnostics; counts are not normalized compute units.",
        "h1": "NOT_TESTED",
        "h2": "NOT_TESTED",
        "h3": status,
        "interpretation": "Applies only to supporting-document title retrieval for eligible HotpotQA bridge questions on this public split.",
    }
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    checksums = []
    for filename in ("manifest.json", "predictions.jsonl", "summary.json"):
        checksums.append(f"{sha256_file(args.out / filename)}  {filename}")
    (args.out / "SHA256SUMS").write_text("\n".join(checksums) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
