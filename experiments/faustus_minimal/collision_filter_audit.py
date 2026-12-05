"""Synthetic mechanics and pair-count audit for the Table 3 collision filter."""
import argparse
import hashlib
import json
import platform
import random
import statistics
import time
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.faustus_minimal.marker_states import COLLISIONS, collision_pair_counts, propose_collisions

SHAPES = ("Elaboration", "Ref", "Constraint", "View", "Filler")
SIZES = (20, 40, 80, 160, 320, 640)
SEEDS = (211, 223, 227)
TIMING_REPEATS = 20


def make_records(seed, size):
    rng = random.Random(seed)
    order = list(SHAPES)
    rng.shuffle(order)
    return {"shared-concept": [
        (f"m{i:04d}", order[i % len(order)], ("origin", f"path-{seed}-{i}"))
        for i in range(size)
    ]}


def naive_propose(accepted):
    out = []
    pair_checks = 0
    for concept, entries in accepted.items():
        for i, left in enumerate(entries):
            for right in entries[i + 1:]:
                pair_checks += 1
                if left[0] == right[0]:
                    continue
                for inference_class in COLLISIONS.get(frozenset((left[1], right[1])), ()):
                    out.append({"concept": concept, "marker_a": left[0], "marker_b": right[0],
                                "suggestion_class": inference_class})
    return out, pair_checks


def canonical(rows):
    return Counter((row["concept"], *sorted((row["marker_a"], row["marker_b"])), row["suggestion_class"]) for row in rows)


def timed(function):
    start = time.perf_counter_ns()
    result = function()
    return result, time.perf_counter_ns() - start


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    rows = []
    for seed in SEEDS:
        for size in SIZES:
            accepted = make_records(seed, size)
            reference, naive_checks = naive_propose(accepted)
            optimized = propose_collisions(accepted)
            assert canonical(reference) == canonical(optimized), (seed, size, "candidate mismatch")
            counts = collision_pair_counts(accepted)["shared-concept"]
            assert counts["naive_all_pairs"] == naive_checks
            assert counts["table3_compatible_pairs"] < naive_checks
            # One warm-up call, then fixed-count repeated timings.
            propose_collisions(accepted)
            naive_times = [timed(lambda: naive_propose(accepted))[1] for _ in range(TIMING_REPEATS)]
            optimized_times = [timed(lambda: propose_collisions(accepted))[1] for _ in range(TIMING_REPEATS)]
            rows.append(dict(seed=seed, marker_count=size, property_counts={shape: sum(x[1] == shape for x in accepted["shared-concept"]) for shape in SHAPES},
                             naive_all_pair_checks=naive_checks,
                             table3_compatible_pair_checks=counts["table3_compatible_pairs"],
                             pair_check_reduction_fraction=1-counts["table3_compatible_pairs"]/naive_checks,
                             candidate_count=len(optimized), candidates_match=True,
                             median_naive_time_ns=statistics.median(naive_times),
                             median_indexed_time_ns=statistics.median(optimized_times),
                             naive_timing_samples_ns=naive_times, indexed_timing_samples_ns=optimized_times))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    (out / "metrics.json").write_text(json.dumps(rows, indent=2) + "\n")
    manifest = dict(status="SYNTHETIC_TABLE3_COLLISION_FILTER_COMPONENT_AUDIT_NOT_CONFIRMATORY",
                    python=platform.python_version(), platform=platform.platform(), seeds=SEEDS, marker_counts=SIZES,
                    path_properties=SHAPES, timings_per_method=TIMING_REPEATS, warmup_calls=1,
                    candidate_equivalence="canonical multiset of concept, unordered marker pair, inference class",
                    limitations=["single synthetic concept with balanced property groups", "dummy provenance only",
                                 "excludes graph traversal, marker propagation, semantics, and antipromiscuity",
                                 "timing is exploratory Python wall time; pair counts are primary",
                                 "not an H1/H2/H3 test or evidence of end-to-end FAUSTUS advantage"])
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for name in ("manifest.json", "metrics.json"):
        digest = hashlib.sha256((out / name).read_bytes()).hexdigest()
        with (out / "SHA256SUMS").open("a") as sums:
            sums.write(f"{digest}  {name}\n")
    print(json.dumps([{k: r[k] for k in ("seed", "marker_count", "naive_all_pair_checks", "table3_compatible_pair_checks", "candidate_count", "candidates_match", "median_naive_time_ns", "median_indexed_time_ns")} for r in rows], indent=2))


if __name__ == "__main__":
    main()
