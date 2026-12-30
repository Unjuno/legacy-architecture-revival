#!/usr/bin/env python3
"""Exact pre-data arithmetic for R107's fixed 15 D* witness-length draws.

No RNG, graph record, seed, label, model, or prototype output is accessed.
"""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

D_STAR_SLOTS = 15  # 5 Table-3 pairings expanded to ten path halves
D_STAR_VALUES = (0, 1, 2)
FIXED_WITNESS_FACTS = 23
TOTAL_FACTS = {"sparse": 160, "dense": 640}

# Exact convolution of the uniform {0,1,2} length for each of 15 slots.
dist = Counter({0: 1})
for _ in range(D_STAR_SLOTS):
    nxt = Counter()
    for partial, count in dist.items():
        for value in D_STAR_VALUES:
            nxt[partial + value] += count
    dist = nxt

ways = 3 ** D_STAR_SLOTS
assert sum(dist.values()) == ways
witness_histogram = {
    str(FIXED_WITNESS_FACTS + extra): count
    for extra, count in sorted(dist.items())
}
mean_extra = Fraction(D_STAR_SLOTS, 1)  # each uniform {0,1,2} slot has mean 1
variance_extra = Fraction(D_STAR_SLOTS * 2, 3)
mean_witness = FIXED_WITNESS_FACTS + mean_extra
out = {
    "status": "EXACT_PRE_DATA_ARITHMETIC_ONLY",
    "seed_or_record_accessed": False,
    "label_or_model_accessed": False,
    "d_star_slots": D_STAR_SLOTS,
    "assignments_enumerated_exactly": ways,
    "fixed_non_d_star_witness_facts": FIXED_WITNESS_FACTS,
    "witness_fact_count_min": FIXED_WITNESS_FACTS,
    "witness_fact_count_max": FIXED_WITNESS_FACTS + 2 * D_STAR_SLOTS,
    "witness_fact_count_mean": float(mean_witness),
    "witness_fact_count_variance": float(variance_extra),
    "witness_fact_count_sd": float(variance_extra) ** 0.5,
    "witness_fact_count_exact_histogram": witness_histogram,
    "density": {},
    "interpretation": "Density labels refer to exact total primitive-fact counts. The expected witness/noise split follows only from the written independent uniform D* length rule; it is not an observed dataset statistic or evidence of semantic balance.",
}
for density, total in TOTAL_FACTS.items():
    noise_min = total - (FIXED_WITNESS_FACTS + 2 * D_STAR_SLOTS)
    noise_max = total - FIXED_WITNESS_FACTS
    noise_mean = Fraction(total, 1) - mean_witness
    out["density"][density] = {
        "total_primitive_facts_per_graph": total,
        "noise_fact_count_min": noise_min,
        "noise_fact_count_max": noise_max,
        "noise_fact_count_mean": float(noise_mean),
        "expected_noise_fraction_of_total": float(noise_mean / total),
        "witness_fraction_range": [
            round((total - noise_max) / total, 8),
            round((total - noise_min) / total, 8),
        ],
    }
Path("results/r107_density_noise_arithmetic_20261208_r1/arithmetic.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps({k: v for k, v in out.items() if k != "witness_fact_count_exact_histogram"}, indent=2))
