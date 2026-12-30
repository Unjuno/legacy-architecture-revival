"""Exhaustive noun-lexicon census for all-senses relation contradictions."""
from __future__ import annotations

from functools import lru_cache
from itertools import combinations
import json
import resource
import time

from audit_wordnet_pointer_semantics import DB, EXPECTED_ARCHIVE_SHA256, read_data, read_index


def main():
    index, index_lemmas, index_errors = read_index(DB / "index.noun")
    records, edges, pointer_stats, data_errors, data_bytes = read_data(DB / "data.noun")
    if index_errors or data_errors:
        raise RuntimeError("strict WordNet parser integrity failure")
    if pointer_stats["lexical_noun_hypernyms"] or pointer_stats["wrong_pos_noun_hypernyms"]:
        raise RuntimeError("unexpected lexical/non-noun @ or @i pointer")
    if any(offset not in records for offsets in index.values() for offset in offsets):
        raise RuntimeError("index offset does not resolve")

    lemmas = sorted(index)
    lemma_ids = {lemma: i for i, lemma in enumerate(lemmas)}
    n = len(lemmas)
    synset_lemmas = {offset: tuple(lemma_ids[word] for word in words if word in lemma_ids)
                     for offset, words in records.items()}
    offset_lemmas = {offsets: lemma for lemma, offsets in index.items()}

    @lru_cache(maxsize=None)
    def ancestors(offset):
        found, pending = set(), list(edges.get(offset, ()))
        while pending:
            current = pending.pop()
            if current in found:
                continue
            found.add(current)
            pending.extend(edges.get(current, ()))
        return frozenset(found)

    started = time.perf_counter()
    # Encode ordered pair (i,j) as i*n+j to keep the exact pair census compact.
    directed_pairs = set()
    equivalent_pairs = set()
    for offset, members in synset_lemmas.items():
        for left, right in combinations(members, 2):
            equivalent_pairs.add(min(left, right) * n + max(left, right))
        for parent in ancestors(offset):
            for left in members:
                for right in synset_lemmas.get(parent, ()):
                    if left != right:
                        directed_pairs.add(left * n + right)

    bidirectional = []
    for code in directed_pairs:
        left, right = divmod(code, n)
        if left < right and right * n + left in directed_pairs:
            bidirectional.append((left, right))

    equivalence_direction = []
    for code in equivalent_pairs:
        left, right = divmod(code, n)
        if left * n + right in directed_pairs or right * n + left in directed_pairs:
            equivalence_direction.append((left, right))

    def witnesses(left_id, right_id):
        left, right = lemmas[left_id], lemmas[right_id]
        l_offsets, r_offsets = set(index[left]), set(index[right])
        shared = sorted(l_offsets & r_offsets)
        l_to_r = sorted((lo, ro) for lo in l_offsets for ro in r_offsets if ro in ancestors(lo))
        r_to_l = sorted((ro, lo) for ro in r_offsets for lo in l_offsets if lo in ancestors(ro))
        return {"shared_synsets": [f"{x:08d}" for x in shared[:3]],
                "left_sense_to_right_sense_hypernym_paths": [
                    [f"{a:08d}", f"{b:08d}"] for a, b in l_to_r[:3]],
                "right_sense_to_left_sense_hypernym_paths": [
                    [f"{a:08d}", f"{b:08d}"] for a, b in r_to_l[:3]]}

    examples = []
    for category, pairs in (("BIDIRECTIONAL", bidirectional),
                            ("EQUIVALENCE_PLUS_DIRECTION", equivalence_direction)):
        for left_id, right_id in sorted(pairs, key=lambda p: (lemmas[p[0]], lemmas[p[1]]))[:25]:
            left, right = lemmas[left_id], lemmas[right_id]
            examples.append({"category": category, "left": left, "right": right,
                             "left_sense_count": len(index[left]),
                             "right_sense_count": len(index[right]),
                             "witnesses": witnesses(left_id, right_id)})

    elapsed = time.perf_counter() - started
    passed = bool(bidirectional or equivalence_direction)
    result = {
        "status": "PASS_ALL_SENSES_CONFLICT_EXISTS" if passed else "FAIL_NO_CONFLICT_FOUND",
        "hypothesis": "existential all-senses noun aggregation produces at least one contradiction",
        "source_archive_sha256": EXPECTED_ARCHIVE_SHA256,
        "source": {"noun_lemma_count": len(index), "noun_synset_count": len(records),
                   "data_noun_bytes": data_bytes,
                   "semantic_hypernym_pointers": pointer_stats["semantic_noun_hypernyms"]},
        "census": {"distinct_lemma_pairs_with_any_hypernym_direction": len(directed_pairs),
                   "distinct_equivalent_lemma_pairs": len(equivalent_pairs),
                   "bidirectional_conflict_pairs": len(bidirectional),
                   "equivalent_plus_direction_pairs": len(equivalence_direction),
                   "elapsed_seconds_descriptive_only": elapsed,
                   "process_peak_rss_kib_descriptive_only": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
        "examples": examples,
        "limits": ["exhaustive census over WordNet 3.0 noun senses only",
                   "contradictory categories arise from different senses; not an inconsistency in WordNet",
                   "no contextual WSD, benchmark data, H1/H2/H3, accuracy, or efficiency comparison"],
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
