#!/usr/bin/env python3
"""Independent verifier for a saved HotpotQA evidence retrieval run."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import re
import unicodedata
from pathlib import Path
from typing import Any

import numpy as np
import pyarrow.parquet as pq

EXPECTED_SHA256 = "c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6"
BOOTSTRAP_SEED = 314159
BOOTSTRAP_N = 10_000
WORD_RE = re.compile(r"\w+", flags=re.UNICODE)


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def words(value: str) -> list[str]:
    return WORD_RE.findall(unicodedata.normalize("NFKC", value).casefold())


def phrase_in(text_words: list[str], target_words: list[str]) -> bool:
    m = len(target_words)
    return m > 0 and any(text_words[j:j + m] == target_words for j in range(len(text_words) - m + 1))


def reference_bm25(question: str, titles: list[str], sentence_lists: list[list[str]]) -> list[int]:
    q = words(question)
    docs = [words(titles[i] + " " + " ".join(sentence_lists[i])) for i in range(len(titles))]
    tfs = [collections.Counter(doc) for doc in docs]
    dfs: collections.Counter[str] = collections.Counter()
    for tf in tfs:
        for term in tf:
            dfs[term] += 1
    lengths = [len(doc) for doc in docs]
    avg_len = sum(lengths) / len(lengths)
    scores = []
    for tf, length in zip(tfs, lengths):
        s = 0.0
        for term in q:
            count = tf[term]
            if count:
                inverse = math.log(1 + (len(docs) - dfs[term] + 0.5) / (dfs[term] + 0.5))
                s += inverse * count * 2.2 / (count + 1.2 * (1 - 0.75 + 0.75 * length / avg_len))
        scores.append(s)
    return sorted(range(len(docs)), key=lambda i: (-scores[i], i))[:2]


def reference_marker(question: str, titles: list[str], sentence_lists: list[list[str]]) -> list[int]:
    title_words = [words(x) for x in titles]
    qwords = words(question)
    origins = [i for i, title in enumerate(title_words) if phrase_in(qwords, title)]
    adjacency = [set() for _ in titles]
    for source, sentences in enumerate(sentence_lists):
        for sentence in sentences:
            sentence_words = words(sentence)
            for target in range(len(titles)):
                if target != source and phrase_in(sentence_words, title_words[target]):
                    adjacency[source].add(target)
    distances: dict[int, dict[int, int]] = {}
    for origin in origins:
        distance = {origin: 0}
        frontier = [origin]
        while frontier:
            current = frontier.pop(0)
            depth = distance[current]
            if depth == 2:
                continue
            for target in adjacency[current]:
                if target not in distance:
                    distance[target] = depth + 1
                    frontier.append(target)
        distances[origin] = distance
    if not origins:
        return [0, 1]
    rank = []
    for target in range(len(titles)):
        seen_distances = [d[target] for d in distances.values() if target in d]
        rank.append((-len(seen_distances), sum(seen_distances), target))
    return [row[2] for row in sorted(rank)[:2]]


def percentile_ci_mean(delta: np.ndarray) -> list[float]:
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    values = np.empty(BOOTSTRAP_N)
    n = len(delta)
    for start in range(0, BOOTSTRAP_N, 128):
        count = min(128, BOOTSTRAP_N - start)
        draw = rng.integers(0, n, size=(count, n))
        values[start:start + count] = delta[draw].mean(axis=1)
    return [float(x) for x in np.quantile(values, [0.025, 0.975])]


def percentile_ci_median(value: np.ndarray, seed: int) -> list[float]:
    rng = np.random.default_rng(seed)
    values = np.empty(BOOTSTRAP_N)
    n = len(value)
    for start in range(0, BOOTSTRAP_N, 128):
        count = min(128, BOOTSTRAP_N - start)
        draw = rng.integers(0, n, size=(count, n))
        values[start:start + count] = np.median(value[draw], axis=1)
    return [float(x) for x in np.quantile(values, [0.025, 0.975])]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--run", required=True, type=Path)
    args = ap.parse_args()
    assert file_hash(args.input) == EXPECTED_SHA256, "dataset hash mismatch"
    manifest = json.loads((args.run / "manifest.json").read_text())
    summary = json.loads((args.run / "summary.json").read_text())
    assert manifest["dataset"]["input_sha256"] == EXPECTED_SHA256
    sums = args.run / "SHA256SUMS"
    for line in sums.read_text().splitlines():
        digest, filename = line.split(maxsplit=1)
        assert file_hash(args.run / filename.strip()) == digest, f"checksum mismatch: {filename}"
    runner_sha = manifest["environment"].get("runner_sha256")
    if runner_sha:
        repo = Path(__file__).resolve().parents[1]
        assert file_hash(repo / "experiments/hotpotqa_evidence_retrieval/run_pilot.py") == runner_sha
    rows = pq.read_table(args.input, use_threads=False).to_pylist()
    expected = {}
    for row in rows:
        c = row["context"]
        sf = row["supporting_facts"]
        if row["type"] != "bridge" or len(c["title"]) != 10 or len(set(sf["title"])) != 2:
            continue
        titles = c["title"]
        gold = [titles.index(x) for x in sorted(set(sf["title"]))]
        expected[row["id"]] = (row["question"], titles, c["sentences"], gold)
    predictions = [json.loads(line) for line in (args.run / "predictions.jsonl").read_text().splitlines() if line]
    assert len(predictions) == 5899 == len(expected)
    assert len({p["id"] for p in predictions}) == len(predictions)
    bm25_exact, marker_exact = [], []
    bm25_hits = marker_hits = 0
    for p in predictions:
        q, titles, sentences, gold = expected[p["id"]]
        rb = reference_bm25(q, titles, sentences)
        rm = reference_marker(q, titles, sentences)
        assert p["gold_context_indices"] == gold
        assert p["bm25_context_indices"] == rb, f"BM25 mismatch for {p['id']}"
        assert p["marker_context_indices"] == rm, f"marker mismatch for {p['id']}"
        bm25_exact.append(float(set(rb) == set(gold)))
        marker_exact.append(float(set(rm) == set(gold)))
        bm25_hits += len(set(rb) & set(gold))
        marker_hits += len(set(rm) & set(gold))
    n = len(predictions)
    b_acc = sum(bm25_exact) / n
    m_acc = sum(marker_exact) / n
    delta = np.asarray(marker_exact) - np.asarray(bm25_exact)
    ci = percentile_ci_mean(delta)
    assert abs(b_acc - summary["bm25"]["exact_two_title_accuracy"]) < 1e-12
    assert abs(m_acc - summary["marker_passing"]["exact_two_title_accuracy"]) < 1e-12
    assert abs((m_acc - b_acc) - summary["paired_marker_minus_bm25_accuracy_delta"]) < 1e-12
    assert np.allclose(ci, summary["paired_accuracy_delta_95_ci"], atol=1e-12)
    assert bm25_hits == summary["bm25"]["correct_support_titles"]
    assert marker_hits == summary["marker_passing"]["correct_support_titles"]
    # Recompute the paired latency summary from saved numeric observations.
    b_times = np.array([np.median(p["bm25_latency_ms_by_repeat"]) for p in predictions])
    m_times = np.array([np.median(p["marker_latency_ms_by_repeat"]) for p in predictions])
    ratio = b_times / np.maximum(m_times, 1e-9)
    lci = percentile_ci_median(ratio, manifest["bootstrap"]["latency_seed"])
    assert np.allclose(lci, summary["median_per_query_latency_ms"]["paired_speedup_ratio_95_ci"], atol=1e-12)
    print(json.dumps({
        "verified_records": n,
        "bm25_exact_accuracy": b_acc,
        "marker_exact_accuracy": m_acc,
        "paired_accuracy_delta": m_acc - b_acc,
        "paired_accuracy_ci": ci,
        "median_latency_ms": {"bm25": float(np.median(b_times)), "marker": float(np.median(m_times))},
        "marker_speedup_ci": lci,
        "status": summary["study_status"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
