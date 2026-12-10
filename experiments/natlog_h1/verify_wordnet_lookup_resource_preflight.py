"""Independent verifier for frozen WordNet 3.0 lookup probes."""
import json
import sys
from pathlib import Path


FROZEN_PAIRS = [
    ("dog", "animal"), ("animal", "dog"), ("poodle", "dog"), ("oak", "tree"),
    ("tree", "oak"), ("car", "automobile"), ("automobile", "car"), ("dog", "cat"),
    ("entity", "dog"), ("unknownlemmalegacyprobe", "dog"),
]
ALLOWED = {"EQUIVALENT", "LEFT_ENTAILS_RIGHT", "RIGHT_ENTAILS_LEFT",
           "NO_DIRECT_SYNSET_OR_HYPERNYM"}


def main(path):
    d = json.loads(Path(path).read_text())
    assert d["status"] == "PASS_LOOKUP_RESOURCE_PROFILE_ONLY"
    assert d["archive_bytes"] == 10_518_425
    assert d["archive_sha256"] == "658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8"
    assert len(d["probe_results"]) == len(FROZEN_PAIRS)
    observed_pairs = [(r["left"], r["right"]) for r in d["probe_results"]]
    assert observed_pairs == FROZEN_PAIRS
    assert all(r["categories"] and set(r["categories"]) <= ALLOWED for r in d["probe_results"])
    assert d["warm_query_count"] == 10_000
    assert d["noun_lemma_count"] > 100_000
    assert d["noun_synset_count"] > 80_000
    assert d["process_peak_rss_kib"] > 0
    print(json.dumps({"status": "PASS_INDEPENDENT_WORDNET_OUTPUT_STRUCTURE_AUDIT",
                      "probe_count": len(observed_pairs),
                      "warm_queries": d["warm_query_count"],
                      "recorded_archive_hash_matches_frozen_value": True,
                      "exact_semantic_labels_preregistered": False}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])
