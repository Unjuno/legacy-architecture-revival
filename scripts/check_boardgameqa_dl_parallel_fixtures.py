#!/usr/bin/env python3
"""Check the authored ground fixtures against the paper-derived prototype."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "boardgameqa_dl_parallel"))
from oracle import Literal as L, Rule as R, Theory, classify, compute_closures  # noqa: E402


def lit(pred: str, *args: str, neg: bool = False) -> L:
    return L(pred, tuple(args), neg)


fixtures = [
    ("F1_fact", Theory(frozenset({lit("bird", "t")}), ()), lit("bird", "t"), "PROVED",
     {"delta": ["bird(t)"], "lambda": ["bird(t)"], "partial": ["bird(t)"]}),
    ("F1_fact_complement", Theory(frozenset({lit("bird", "t")}), ()), lit("bird", "t", neg=True), "DISPROVED",
     {"delta": ["bird(t)"], "lambda": ["bird(t)"], "partial": ["bird(t)"]}),
    ("F2_default", Theory(frozenset({lit("bird", "t")}), (
        R("r1", (lit("bird", "t"),), lit("flies", "t")),)), lit("flies", "t"), "PROVED",
     {"delta": ["bird(t)"], "lambda": ["bird(t)", "flies(t)"], "partial": ["bird(t)", "flies(t)"]}),
    ("F3_priority", Theory(frozenset({lit("penguin", "t")}), (
        R("r1", (lit("bird", "t"),), lit("flies", "t")),
        R("r2", (lit("penguin", "t"),), lit("flies", "t", neg=True)),
        R("r3", (lit("penguin", "t"),), lit("bird", "t"), "strict"),
    ), frozenset({("r2", "r1")})), lit("flies", "t"), "DISPROVED",
     {"delta": ["bird(t)", "penguin(t)"], "lambda": ["bird(t)", "¬flies(t)", "flies(t)", "penguin(t)"], "partial": ["bird(t)", "¬flies(t)", "penguin(t)"]}),
    ("F4_tied_conflict", Theory(frozenset({lit("a", "x"), lit("b", "x")}), (
        R("r1", (lit("a", "x"),), lit("q", "x")),
        R("r2", (lit("b", "x"),), lit("q", "x", neg=True)),
    )), lit("q", "x"), "UNKNOWN",
     {"delta": ["a(x)", "b(x)"], "lambda": ["a(x)", "b(x)", "q(x)", "¬q(x)"], "partial": ["a(x)", "b(x)"]}),
    ("F5_team_defeat", Theory(frozenset({lit(p, "x") for p in ("a", "b", "c", "d")}), (
        R("r1", (lit("a", "x"),), lit("q", "x")),
        R("r2", (lit("b", "x"),), lit("q", "x")),
        R("s1", (lit("c", "x"),), lit("q", "x", neg=True)),
        R("s2", (lit("d", "x"),), lit("q", "x", neg=True)),
    ), frozenset({("r1", "s1"), ("r2", "s2")})), lit("q", "x"), "PROVED",
     {"delta": ["a(x)", "b(x)", "c(x)", "d(x)"], "lambda": ["a(x)", "b(x)", "c(x)", "d(x)", "q(x)", "¬q(x)"], "partial": ["a(x)", "b(x)", "c(x)", "d(x)", "q(x)"]}),
    ("F6_ambiguity_propagation", Theory(frozenset({lit("quaker", "nixon"), lit("republican", "nixon")}), (
        R("r1", (lit("quaker", "nixon"),), lit("pacifist", "nixon")),
        R("r2", (lit("republican", "nixon"),), lit("pacifist", "nixon", neg=True)),
        R("r3", (lit("pacifist", "nixon"),), lit("continues_war", "nixon", neg=True)),
        R("r4", (lit("republican", "nixon"),), lit("continues_war", "nixon")),
    )), lit("continues_war", "nixon"), "UNKNOWN",
     {"delta": ["quaker(nixon)", "republican(nixon)"], "lambda": ["¬continues_war(nixon)", "¬pacifist(nixon)", "continues_war(nixon)", "pacifist(nixon)", "quaker(nixon)", "republican(nixon)"], "partial": ["quaker(nixon)", "republican(nixon)"]}),
    ("F7_existential_witness", Theory(frozenset({lit("p", "x2", "a")}), (
        R("r_x1", (lit("p", "x1", "a"),), lit("q", "c")),
        R("r_x2", (lit("p", "x2", "a"),), lit("q", "c")),
    )), lit("q", "c"), "PROVED",
     {"delta": ["p(x2,a)"], "lambda": ["p(x2,a)", "q(c)"], "partial": ["p(x2,a)", "q(c)"]}),
    ("F7_existential_no_witness", Theory(frozenset(), (
        R("r_x1", (lit("p", "x1", "a"),), lit("q", "c")),
        R("r_x2", (lit("p", "x2", "a"),), lit("q", "c")),
    )), lit("q", "c"), "UNKNOWN",
     {"delta": [], "lambda": [], "partial": []}),
    ("F8_defeater_blocks_only", Theory(frozenset({lit("a", "x"), lit("b", "x")}), (
        R("r1", (lit("a", "x"),), lit("q", "x")),
        R("d1", (lit("b", "x"),), lit("q", "x", neg=True), "defeater"),
    )), lit("q", "x"), "UNKNOWN",
     {"delta": ["a(x)", "b(x)"], "lambda": ["a(x)", "b(x)", "q(x)"], "partial": ["a(x)", "b(x)"]}),
    ("F8_defeater_no_conclusion", Theory(frozenset({lit("a", "x"), lit("b", "x")}), (
        R("r1", (lit("a", "x"),), lit("q", "x")),
        R("d1", (lit("b", "x"),), lit("q", "x", neg=True), "defeater"),
    )), lit("q", "x", neg=True), "UNKNOWN",
     {"delta": ["a(x)", "b(x)"], "lambda": ["a(x)", "b(x)", "q(x)"], "partial": ["a(x)", "b(x)"]}),
]

rows = []
for name, theory, query, expected_label, expected_closures in fixtures:
    result = compute_closures(theory)
    observed_closures = {
        "delta": sorted(map(str, result.delta)),
        "lambda": sorted(map(str, result.lambda_support)),
        "partial": sorted(map(str, result.defeasible)),
    }
    # Sort expected values before comparing because fixture prose is not canonical order.
    normalized_expected = {key: sorted(values) for key, values in expected_closures.items()}
    row = {
        "fixture": name,
        "expected_label": expected_label,
        "observed_label": classify(query, result.defeasible),
        "closures_match": observed_closures == normalized_expected,
        "expected_closures": normalized_expected,
        "observed_closures": observed_closures,
        "iterations": result.iterations,
    }
    rows.append(row)

out = {
    "status": "PASS_MECHANICS_ONLY" if all(
        row["closures_match"] and row["expected_label"] == row["observed_label"] for row in rows
    ) else "FAIL_MECHANICS",
    "scope": "authored finite-ground theories only; no BoardgameQA data",
    "theory": "Maher et al. DL(∂_{||}) positive Δ/λ/∂ closures, candidate implementation",
    "fixtures": rows,
}
print(json.dumps(out, indent=2, ensure_ascii=False))
if out["status"] != "PASS_MECHANICS_ONLY":
    raise SystemExit(1)
