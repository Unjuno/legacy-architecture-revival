"""WordNet 3.0 local lexical lookup profile on frozen hand-made probes."""
from __future__ import annotations

import json
import resource
import statistics
import time
from pathlib import Path

from nltk.corpus.reader import WordNetCorpusReader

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


def ancestors(synset):
    found, stack = set(), list(synset.hypernyms()) + list(synset.instance_hypernyms())
    while stack:
        cur = stack.pop()
        if cur in found:
            continue
        found.add(cur)
        stack.extend(cur.hypernyms())
        stack.extend(cur.instance_hypernyms())
    return found


def classify(wn, left, right):
    ls = wn.synsets(left, pos="n")
    rs = wn.synsets(right, pos="n")
    lnames, rnames = set(ls), set(rs)
    labels = set()
    if lnames & rnames:
        labels.add("EQUIVALENT")
    l_anc = {s: ancestors(s) for s in ls}
    r_anc = {s: ancestors(s) for s in rs}
    if any(r in l_anc[l] for l in ls for r in rs):
        labels.add("LEFT_ENTAILS_RIGHT")
    if any(l in r_anc[r] for l in ls for r in rs):
        labels.add("RIGHT_ENTAILS_LEFT")
    if not labels:
        labels.add("NO_DIRECT_SYNSET_OR_HYPERNYM")
    return {"left": left, "right": right, "left_sense_count": len(ls),
            "right_sense_count": len(rs), "categories": sorted(labels)}


def percentile(sorted_values, fraction):
    return sorted_values[min(len(sorted_values) - 1, int((len(sorted_values) - 1) * fraction))]


def main():
    if not DB.is_dir():
        raise FileNotFoundError(DB)
    db_files = sorted(p for p in DB.iterdir() if p.is_file())
    open_start = time.perf_counter()
    wn = WordNetCorpusReader(str(DB), None)
    reader_construct_seconds = time.perf_counter() - open_start

    first_start = time.perf_counter()
    first = classify(wn, *PAIRS[0])
    first_query_seconds = time.perf_counter() - first_start

    probe_results = [first]
    for left, right in PAIRS[1:]:
        probe_results.append(classify(wn, left, right))

    one_round = lambda: [classify(wn, left, right) for left, right in PAIRS]
    one_round()  # explicit warm-up; excluded below
    times = []
    start = time.perf_counter()
    for _ in range(REPEATS):
        for left, right in PAIRS:
            t0 = time.perf_counter()
            classify(wn, left, right)
            times.append(time.perf_counter() - t0)
    total = time.perf_counter() - start
    ordered = sorted(times)
    result = {
        "status": "PASS_LOOKUP_RESOURCE_PROFILE_ONLY",
        "wordnet_version": "3.0",
        "nltk_version": __import__("nltk").__version__,
        "database_directory": str(DB),
        "archive_bytes": 10_518_425,
        "archive_sha256": "658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8",
        "database_files": [{"name": p.name, "bytes": p.stat().st_size} for p in db_files],
        "database_bytes": sum(p.stat().st_size for p in db_files),
        "reader_construct_seconds": reader_construct_seconds,
        "first_query_seconds_including_lazy_index_access": first_query_seconds,
        "frozen_probe_results": probe_results,
        "warm_query_count": len(times),
        "warm_query_total_seconds": total,
        "warm_query_median_ms": statistics.median(times) * 1000,
        "warm_query_p95_ms": percentile(ordered, 0.95) * 1000,
        "warm_queries_per_second": len(times) / total,
        "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "limits": ["noun-only all-senses relation screen", "hand-authored pairs only",
                   "warm repeated pair cache profile, not unique-lemma production rate",
                   "no WHiC/FraCaS rows or WordNet example sentences queried",
                   "no five-label answer mapping, accuracy, H1/H2/H3 or energy result"],
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
