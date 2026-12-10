"""Minimal direct WordNet 3.0 DB parser and local lookup resource profile."""
from __future__ import annotations

from functools import lru_cache
import json
import resource
import statistics
import time
from pathlib import Path

DB = Path("/tmp/legacy-wn30/dict")
PAIRS = (
    ("dog", "animal"),
    ("animal", "dog"),
    ("poodle", "dog"),
    ("oak", "tree"),
    ("tree", "oak"),
    ("car", "automobile"),
    ("automobile", "car"),
    ("dog", "cat"),
    ("entity", "dog"),
    ("unknownlemmalegacyprobe", "dog"),
)
REPEATS = 1000


def load_lemma_index(path):
    result = {}
    with path.open("rb") as f:
        for line in f:
            if not line.strip() or line[:1].isspace():
                continue
            fields = line.split()
            lemma = fields[0].decode("ascii").casefold()
            synset_count, pointer_count = int(fields[2]), int(fields[3])
            offset_start = 4 + pointer_count + 2
            offsets = tuple(x.decode("ascii") for x in fields[offset_start:offset_start + synset_count])
            result[lemma] = offsets
    return result


def load_hypernym_edges(path):
    edges = {}
    record_count = 0
    with path.open("rb") as f:
        for line in f:
            if not line.strip() or line[:1].isspace():
                continue
            record = line.split(b"|", 1)[0].split()
            offset = record[0].decode("ascii")
            word_count = int(record[3], 16)
            pointer_index = 4 + 2 * word_count
            pointer_count = int(record[pointer_index])
            parents = []
            i = pointer_index + 1
            for _ in range(pointer_count):
                symbol, target_offset, target_pos, _source_target = record[i:i + 4]
                if symbol in {b"@", b"@i"} and target_pos == b"n":
                    parents.append(target_offset.decode("ascii"))
                i += 4
            edges[offset] = tuple(parents)
            record_count += 1
    return edges, record_count


def main():
    if not (DB / "index.noun").is_file() or not (DB / "data.noun").is_file():
        raise FileNotFoundError("WordNet 3.0 noun database files missing")
    idx_start = time.perf_counter()
    lemma_index = load_lemma_index(DB / "index.noun")
    index_seconds = time.perf_counter() - idx_start
    graph_start = time.perf_counter()
    hypernyms, synset_count = load_hypernym_edges(DB / "data.noun")
    graph_seconds = time.perf_counter() - graph_start

    @lru_cache(maxsize=None)
    def ancestors(offset):
        found, stack = set(), list(hypernyms.get(offset, ()))
        while stack:
            cur = stack.pop()
            if cur in found:
                continue
            found.add(cur)
            stack.extend(hypernyms.get(cur, ()))
        return frozenset(found)

    def classify(left, right):
        left_synsets = lemma_index.get(left, ())
        right_synsets = lemma_index.get(right, ())
        right_set = set(right_synsets)
        left_set = set(left_synsets)
        labels = set()
        if left_set & right_set:
            labels.add("EQUIVALENT")
        if any(r in ancestors(l) for l in left_synsets for r in right_synsets):
            labels.add("LEFT_ENTAILS_RIGHT")
        if any(l in ancestors(r) for l in left_synsets for r in right_synsets):
            labels.add("RIGHT_ENTAILS_LEFT")
        if not labels:
            labels.add("NO_DIRECT_SYNSET_OR_HYPERNYM")
        return {"left": left, "right": right,
                "left_sense_count": len(left_synsets),
                "right_sense_count": len(right_synsets),
                "categories": sorted(labels)}

    probe_rows = []
    first_query_seconds = None
    for i, (left, right) in enumerate(PAIRS):
        start = time.perf_counter()
        row = classify(left, right)
        elapsed = time.perf_counter() - start
        if i == 0:
            first_query_seconds = elapsed
        row["first_observation_seconds"] = elapsed
        probe_rows.append(row)

    times = []
    start_total = time.perf_counter()
    for _ in range(REPEATS):
        for left, right in PAIRS:
            start = time.perf_counter()
            classify(left, right)
            times.append(time.perf_counter() - start)
    total = time.perf_counter() - start_total
    ordered = sorted(times)
    result = {
        "status": "PASS_LOOKUP_RESOURCE_PROFILE_ONLY",
        "reader": "project_minimal_wordnet_3.0_noun_index_and_hypernym_parser",
        "wordnet_version": "3.0",
        "archive_bytes": 10_518_425,
        "archive_sha256": "658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8",
        "index_noun_seconds": index_seconds,
        "data_noun_edges_seconds": graph_seconds,
        "noun_lemma_count": len(lemma_index),
        "noun_synset_count": synset_count,
        "noun_hypernym_edges": sum(len(v) for v in hypernyms.values()),
        "probe_count": len(PAIRS),
        "first_query_seconds_after_index_load": first_query_seconds,
        "probe_results": probe_rows,
        "warm_query_count": len(times),
        "warm_query_total_seconds": total,
        "warm_query_median_ms": statistics.median(times) * 1000,
        "warm_query_p95_ms": ordered[int((len(ordered) - 1) * 0.95)] * 1000,
        "warm_queries_per_second": len(times) / total,
        "ancestor_cache_info": ancestors.cache_info()._asdict(),
        "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "limits": ["noun-only all-senses relation screen", "hand-authored pairs only",
                   "warm repeated pair cache profile, not unique-lemma production rate",
                   "uses only index.noun/data.noun and @/@i noun links",
                   "no WHiC/FraCaS rows or WordNet example sentences queried",
                   "no five-label answer mapping, accuracy, H1/H2/H3 or energy result"],
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
