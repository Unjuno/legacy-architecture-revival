"""Independent strict audit of WordNet 3.0 noun offsets and pointer semantics."""
from __future__ import annotations

from collections import deque
import json
from pathlib import Path


DB = Path("/tmp/legacy-wn30/dict")
FROZEN = (
    ("sparrow", "bird", {"LEFT_ENTAILS_RIGHT"}),
    ("bird", "sparrow", {"RIGHT_ENTAILS_LEFT"}),
    ("salmon", "fish", {"LEFT_ENTAILS_RIGHT"}),
    ("fish", "salmon", {"RIGHT_ENTAILS_LEFT"}),
    ("dolphin", "mammal", {"LEFT_ENTAILS_RIGHT"}),
    ("mammal", "dolphin", {"RIGHT_ENTAILS_LEFT"}),
    ("robin", "bird", {"LEFT_ENTAILS_RIGHT"}),
    ("bird", "robin", {"RIGHT_ENTAILS_LEFT"}),
    ("legacy_unseen_wn_audit_probe_2026", "fish", {"OOV"}),
)
EXPECTED_ARCHIVE_SHA256 = "658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8"


def read_index(path):
    lemma_to_offsets = {}
    offset_to_lemmas = {}
    malformed = []
    with path.open("rb") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip() or line.startswith(b"  "):
                continue
            fields = line.split()
            try:
                lemma = fields[0].decode("ascii")
                pos = fields[1].decode("ascii")
                synset_count, pointer_count = int(fields[2]), int(fields[3])
                offset_start = 6 + pointer_count
                offsets = tuple(int(x) for x in fields[offset_start:])
                if pos != "n" or len(offsets) != synset_count or int(fields[4 + pointer_count]) != synset_count:
                    raise ValueError("index field-count/sense-count mismatch")
                if any(len(x) != 8 for x in fields[offset_start:]):
                    raise ValueError("non-8-digit synset offset")
                lemma_to_offsets[lemma] = offsets
                for offset in offsets:
                    offset_to_lemmas.setdefault(offset, set()).add(lemma)
            except (IndexError, UnicodeDecodeError, ValueError) as exc:
                malformed.append({"line": line_no, "error": str(exc)})
    return lemma_to_offsets, offset_to_lemmas, malformed


def read_data(path):
    records = {}
    malformed = []
    hypernym_edges = {}
    pointer_stats = {"all_pointers": 0, "noun_hypernym_symbols": 0,
                     "semantic_noun_hypernyms": 0, "lexical_noun_hypernyms": 0,
                     "wrong_pos_noun_hypernyms": 0}
    byte_offset = 0
    with path.open("rb") as stream:
        for line_no, line in enumerate(stream, 1):
            current_offset = byte_offset
            byte_offset += len(line)
            if not line.strip() or line.startswith(b"  "):
                continue
            fields = line.split(b"|", 1)[0].split()
            try:
                offset = int(fields[0])
                lex_file = int(fields[1])
                ss_type = fields[2].decode("ascii")
                word_count = int(fields[3], 16)
                if current_offset != offset:
                    malformed.append({"line": line_no, "error": "record byte offset mismatch",
                                      "declared": offset, "actual": current_offset})
                if ss_type != "n":
                    raise ValueError("non-noun record in data.noun")
                word_start = 4
                words = []
                for _ in range(word_count):
                    words.append(fields[word_start].decode("ascii").casefold())
                    int(fields[word_start + 1], 16)
                    word_start += 2
                pointer_count = int(fields[word_start])
                i = word_start + 1
                parents = []
                for _ in range(pointer_count):
                    symbol, target_raw, target_pos, source_target = fields[i:i + 4]
                    i += 4
                    target = int(target_raw)
                    src_tgt = int(source_target, 16)
                    pointer_stats["all_pointers"] += 1
                    if symbol in {b"@", b"@i"}:
                        pointer_stats["noun_hypernym_symbols"] += 1
                        if target_pos != b"n":
                            pointer_stats["wrong_pos_noun_hypernyms"] += 1
                            malformed.append({"line": line_no, "error": "@/@i target POS not noun"})
                        elif src_tgt == 0:
                            pointer_stats["semantic_noun_hypernyms"] += 1
                            parents.append(target)
                        else:
                            pointer_stats["lexical_noun_hypernyms"] += 1
                            malformed.append({"line": line_no,
                                              "error": "lexical source/target on @/@i excluded from synset graph"})
                records[offset] = tuple(words)
                hypernym_edges[offset] = tuple(parents)
            except (IndexError, UnicodeDecodeError, ValueError) as exc:
                malformed.append({"line": line_no, "error": str(exc)})
    return records, hypernym_edges, pointer_stats, malformed, byte_offset


def graph_cycle_audit(nodes, edges):
    # Kahn topological traversal on child -> hypernym edges.
    indegree = {node: 0 for node in nodes}
    for child, parents in edges.items():
        for parent in parents:
            if parent in indegree:
                indegree[parent] += 1
    queue = deque(node for node, degree in indegree.items() if degree == 0)
    removed = 0
    while queue:
        node = queue.popleft()
        removed += 1
        for parent in edges.get(node, ()):
            if parent not in indegree:
                continue
            indegree[parent] -= 1
            if indegree[parent] == 0:
                queue.append(parent)
    return {"acyclic": removed == len(nodes), "nodes_visited": removed,
            "node_count": len(nodes), "remaining_cycle_nodes": len(nodes) - removed}


def main():
    index, index_lemmas, index_errors = read_index(DB / "index.noun")
    records, edges, pointer_stats, data_errors, data_bytes = read_data(DB / "data.noun")
    missing_offsets = sorted({off for values in index.values() for off in values} - records.keys())
    stale_index_words = []
    for offset, lemmas in index_lemmas.items():
        words = set(records.get(offset, ()))
        for lemma in lemmas:
            if lemma not in words:
                stale_index_words.append({"offset": offset, "lemma": lemma})
    missing_targets = sorted({parent for parents in edges.values() for parent in parents} - records.keys())
    graph_audit = graph_cycle_audit(records, edges)

    @__import__("functools").lru_cache(maxsize=None)
    def ancestors(offset):
        found, pending = set(), list(edges.get(offset, ()))
        while pending:
            current = pending.pop()
            if current in found:
                continue
            found.add(current)
            pending.extend(edges.get(current, ()))
        return frozenset(found)

    def classify(left, right):
        l_offsets, r_offsets = index.get(left, ()), index.get(right, ())
        if not l_offsets or not r_offsets:
            return {"categories": ["OOV"], "left_senses": len(l_offsets),
                    "right_senses": len(r_offsets)}
        labels = set()
        if set(l_offsets) & set(r_offsets):
            labels.add("EQUIVALENT")
        if any(r in ancestors(l) for l in l_offsets for r in r_offsets):
            labels.add("LEFT_ENTAILS_RIGHT")
        if any(l in ancestors(r) for l in l_offsets for r in r_offsets):
            labels.add("RIGHT_ENTAILS_LEFT")
        if not labels:
            labels.add("NO_DIRECT_SYNSET_OR_HYPERNYM")
        return {"categories": sorted(labels), "left_senses": len(l_offsets),
                "right_senses": len(r_offsets)}

    pair_results = []
    for left, right, expected in FROZEN:
        observed = classify(left, right)
        pair_results.append({"left": left, "right": right,
                             "expected": sorted(expected), "observed": observed,
                             "pass": observed["categories"] == sorted(expected)})

    checks = {
        "index_records_parse": not index_errors,
        "data_records_parse_and_offsets": not data_errors,
        "all_index_offsets_resolve": not missing_offsets,
        "index_lemmas_present_in_synsets": not stale_index_words,
        "all_noun_hypernym_targets_resolve": not missing_targets,
        "@_and_@i_are_semantic_noun_links": pointer_stats["wrong_pos_noun_hypernyms"] == 0 and pointer_stats["lexical_noun_hypernyms"] == 0,
        "hypernym_graph_acyclic": graph_audit["acyclic"],
        "frozen_pair_expectations": all(row["pass"] for row in pair_results),
    }
    status = "PASS_POINTER_AND_SELECTED_SEMANTICS_AUDIT" if all(checks.values()) else "FAIL"
    result = {
        "status": status,
        "source_archive_sha256": EXPECTED_ARCHIVE_SHA256,
        "reader": "independent strict parser; source-target filter and byte-offset validation",
        "index_noun": {"lemma_count": len(index), "line_errors": index_errors[:20]},
        "data_noun": {"synset_count": len(records), "file_bytes": data_bytes,
                      "line_errors": data_errors[:20]},
        "integrity": {"missing_index_offsets": missing_offsets[:20],
                      "stale_index_lemmas": stale_index_words[:20],
                      "missing_hypernym_targets": missing_targets[:20],
                      "pointer_counts": pointer_stats, "graph": graph_audit},
        "checks": checks,
        "frozen_pairs": pair_results,
        "limits": ["selected noun synsets only; no contextual WSD",
                   "all-senses relation aggregation can conflict across senses",
                   "no benchmark rows, examples, model, sentence answer, H1/H2/H3, or speed claim"],
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    if status != "PASS_POINTER_AND_SELECTED_SEMANTICS_AUDIT":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
