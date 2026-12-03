"""Fixed all-class marker-count cutoff sensitivity on synthetic FAUSTUS paths."""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.faustus_minimal.combined_dfa_audit import (
    BASE_DEGREES, MARKER_COUNTS, NODE_COUNTS, SEEDS, make_graph,
)
from experiments.faustus_minimal.marker_states import COLLISIONS, propose_collisions, propagate_with_stats

CUTOFFS = (2, 4, 8, 16, 32, None)


def candidate_key(row):
    return (row["concept"], *sorted((row["marker_a"], row["marker_b"])), row["suggestion_class"])


def candidate_hash(candidates):
    payload = "\n".join(json.dumps(row, separators=(",", ":")) for row in sorted(candidates))
    return hashlib.sha256(payload.encode()).hexdigest()


def planted_candidates(origins, marker_properties, hub):
    markers = sorted(origins)
    known = set()
    for i, left in enumerate(markers):
        for right in markers[i + 1:]:
            classes = COLLISIONS.get(frozenset((marker_properties[left], marker_properties[right])), ())
            for inference_class in classes:
                known.add((hub, left, right, inference_class))
    return known


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--baseline", default="results/faustus_representation_pilot/combined_dfa_audit_20261203/metrics.json")
    args = parser.parse_args()
    baseline_rows = json.loads((ROOT / args.baseline).read_text())
    baseline = {(r["seed"], r["nodes"], r["base_out_degree"], r["marker_count"]): r for r in baseline_rows}
    rows = []
    for seed in SEEDS:
        for node_count in NODE_COUNTS:
            for degree in BASE_DEGREES:
                for marker_count in MARKER_COUNTS:
                    graph, origins, marker_properties = make_graph(seed, node_count, degree, marker_count)
                    accepted, work = propagate_with_stats(graph, origins)
                    suggestions = {candidate_key(x) for x in propose_collisions(accepted)}
                    marker_counts = {concept: len({entry[0] for entry in entries}) for concept, entries in accepted.items()}
                    old = baseline[(seed, node_count, degree, marker_count)]
                    assert len(suggestions) == old["candidate_count"]
                    assert len({(m, c, s) for c, entries in accepted.items() for m, s, _ in entries}) == old["accepted_record_count"]
                    assert work["state_expansions"] == old["combined_state_expansions"]
                    assert work["edge_transition_attempts"] == old["combined_edge_attempts"]
                    known = planted_candidates(origins, marker_properties, node_count - 1)
                    full = suggestions
                    assert known <= full, (seed, node_count, degree, marker_count, "planted candidate missing")
                    retained_sets = []
                    for cutoff in CUTOFFS:
                        retained = {c for c in suggestions if cutoff is None or marker_counts.get(c[0], 0) <= cutoff}
                        retained_set = set(retained)
                        retained_sets.append(retained_set)
                        known_retained = retained_set & known
                        rows.append(dict(seed=seed, nodes=node_count, base_out_degree=degree,
                                         marker_count=marker_count, cutoff=cutoff,
                                         accepted_records=old["accepted_record_count"],
                                         unique_markers_at_busiest_concept=max(marker_counts.values(), default=0),
                                         concepts_cut=sum(n > cutoff for n in marker_counts.values()) if cutoff is not None else 0,
                                         uncut_candidate_count=len(full), retained_candidate_count=len(retained_set),
                                         candidate_retention=len(retained_set) / max(1, len(full)),
                                         known_planted_candidate_count=len(known),
                                         known_planted_retained=len(known_retained),
                                         known_planted_recall=len(known_retained) / max(1, len(known)),
                                         retained_candidate_sha256=candidate_hash(retained_set),
                                         state_expansions=work["state_expansions"],
                                         edge_transition_attempts=work["edge_transition_attempts"]))
                    for lower, upper in zip(retained_sets, retained_sets[1:]):
                        assert lower <= upper, (seed, node_count, degree, marker_count, "nonmonotonic retention")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    (out / "metrics.json").write_text(json.dumps(rows, indent=2) + "\n")
    manifest = dict(status="SYNTHETIC_FIXED_MARKER_CUTOFF_NOT_CONFIRMATORY", python=platform.python_version(),
                    platform=platform.platform(), seeds=SEEDS, nodes=NODE_COUNTS, base_out_degrees=BASE_DEGREES,
                    marker_counts=MARKER_COUNTS, cutoffs=CUTOFFS,
                    rule="suppress all Table 3 proposals at a concept when unique accepted marker count exceeds K; None is uncut",
                    baseline_archive=args.baseline,
                    source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                    baseline_source_commit="74136a7", configurations=24, records=len(rows),
                    limitations=["fixed all-class cap is not source's dynamic top-m, class-specific antipromiscuity rule",
                                 "candidate filtering occurs after propagation and gives no runtime savings estimate",
                                 "planted candidates are known positives; all other candidates are unknown, not false positives",
                                 "synthetic shared hub and random edges; no semantics or KODIAK", "not an H1/H2/H3 test"])
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for name in ("manifest.json", "metrics.json"):
        digest = hashlib.sha256((out / name).read_bytes()).hexdigest()
        with (out / "SHA256SUMS").open("a") as sums:
            sums.write(f"{digest}  {name}\n")
    print(f"PASS: {len(rows)} cutoff/configuration rows; baseline work and candidate counts match; retention monotonic")


if __name__ == "__main__":
    main()
